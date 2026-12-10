"""Bound this process tree to a declared resource ceiling, on every platform.

One caller declares the ceiling (``ProcessCapRequest``); this owner decides
which mechanism the running platform can deliver and reports what it applied
(``ProcessCapReport``). Callers never name a mechanism, so there is exactly one
place that knows how a Linux cgroup, a Windows job object and a host with
neither differ.

Two rules separate a broken cap from an absent capability:

* A platform that HAS the capability and fails to apply it is a failure. The
  caller decides whether to refuse; nothing here pretends the cap is in effect.
* A platform that does NOT have the capability reports ``enforced=False`` with
  the portable limits it did apply. Refusing there would make every verb
  unusable on macOS, on Windows and on any Linux without a delegated cgroup v2
  subtree, which is not a safety gain.

The portable limits apply everywhere and need no privilege: the scheduling
floor (where the platform has one) and the parallelism every spawned tool
reads. They are the whole cap when nothing stronger exists.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import atexit
import contextlib
import os
import re
import shlex
import sys
from pathlib import Path
from typing import ClassVar

from flext_core import r

from flext_cli import m, p, t


class FlextCliUtilitiesRuntimeProcessCap:
    """Apply one declared resource ceiling to the current process tree."""

    # Unified cgroup v2 publishes exactly one "0::" line; cgroup v1 publishes
    # numbered controller lines and no such line, and a host without any
    # controller has no file at all.
    _CGROUP_PROC: ClassVar[str] = "/proc/self/cgroup"
    _CGROUP_V2_PREFIX: ClassVar[str] = "0::"
    _CGROUP_ROOT: ClassVar[str] = "/sys/fs/cgroup"
    _SUBTREE_CONTROL: ClassVar[str] = "cgroup.subtree_control"
    _PROCS: ClassVar[str] = "cgroup.procs"
    _CPU_MAX: ClassVar[str] = "cpu.max"
    _MEMORY_MAX: ClassVar[str] = "memory.max"
    _SWAP_MAX: ClassVar[str] = "memory.swap.max"
    _CPU_WEIGHT: ClassVar[str] = "cpu.weight"
    _IO_WEIGHT: ClassVar[str] = "io.weight"
    # Only these two carry the ceiling; a host that cannot write them has no
    # cgroup capability at all. The rest are courtesy limits whose controller
    # this owner does not require.
    _REQUIRED_CONTROLLERS: ClassVar[tuple[str, ...]] = ("cpu", "memory")
    _CPU_PERIOD_USEC: ClassVar[int] = 100000
    _LOWEST_CPU_WEIGHT: ClassVar[str] = "1"
    _LOWEST_IO_WEIGHT: ClassVar[str] = "default 1"
    _NO_SWAP: ClassVar[str] = "0"
    _GROUP_NAME: ClassVar[str] = "flext-cap-{pid}.scope"
    _GROUP_PREFIX: ClassVar[str] = "flext-cap-"
    _GROUP_SUFFIX: ClassVar[str] = ".scope"
    _GROUP_PATTERN: ClassVar[str] = "flext-cap-*.scope"

    # Every parallel tool a capped tree spawns reads one of these. Rust tools
    # (ruff, pyrefly, prek) open one thread per CPU by default, prek caps its
    # own hook concurrency, and the uv toolchain sizes its thread pool here.
    _MAKEFLAGS: ClassVar[str] = "MAKEFLAGS"
    _MAKEFLAGS_JOBS: ClassVar[str] = "-j{}"
    _MAKEFLAGS_JOBS_PATTERN: ClassVar[str] = r"^-?j\d*$|^--jobs(=\d+)?$"
    _PARALLEL_ENV: ClassVar[tuple[str, ...]] = (
        "PYTEST_XDIST_AUTO_NUM_WORKERS",
        "PREK_CONCURRENT_HOOKS",
        "RAYON_NUM_THREADS",
        "UV_THREADPOOL_SIZE",
        "PYTHON_CPU_COUNT",
    )

    @classmethod
    def parallel_environment(
        cls,
        env: t.StrMapping,
        jobs: int,
    ) -> dict[str, str]:
        """Return ``env``'s parallelism variables capped to ``jobs``.

        ``MAKEFLAGS`` keeps every other flag and gets exactly one ``-j<jobs>``;
        a wider ``-j``/``--jobs`` already there is dropped, including the
        separate count of ``-j 64``. Every other variable is set outright.

        Returns:
            Only the variables this cap changes.

        """
        flags: list[str] = []
        tokens = iter(shlex.split(env.get(cls._MAKEFLAGS, "")))
        for flag in tokens:
            if not re.match(cls._MAKEFLAGS_JOBS_PATTERN, flag):
                flags.append(flag)
            elif flag.lstrip("-") in {"j", "jobs"}:
                following = next(tokens, None)
                if following is not None and not following.isdigit():
                    flags.append(following)
        flags.append(cls._MAKEFLAGS_JOBS.format(jobs))
        capped = {cls._MAKEFLAGS: shlex.join(flags)}
        capped.update({name: str(jobs) for name in cls._PARALLEL_ENV})
        return capped

    @classmethod
    def _apply_portable(cls, request: p.Cli.ProcessCapRequest) -> dict[str, str]:
        """Apply the limits that need no privilege and exist on every platform.

        Returns:
            The parallelism variables exported into this process.

        """
        # Windows has no POSIX priority call; where one exists the floor is
        # only ever raised, so this can never grant priority.
        if hasattr(os, "setpriority"):
            with contextlib.suppress(OSError):
                os.setpriority(
                    os.PRIO_PROCESS,
                    0,
                    max(os.getpriority(os.PRIO_PROCESS, 0), request.nice),
                )
        environment = cls.parallel_environment(os.environ, request.max_parallel)
        os.environ.update(environment)
        return environment

    @classmethod
    def _own_cgroup(cls, root: Path) -> Path | None:
        """Return the cgroup v2 directory of this process, if it has one.

        Returns:
            The directory, or ``None`` on macOS, Windows, cgroup v1 and a
            Linux host with no cgroup controller.

        """
        if sys.platform != "linux":
            return None
        try:
            lines = Path(cls._CGROUP_PROC).read_text(encoding="utf-8").splitlines()
        except OSError:
            return None
        own = next(
            (
                line.removeprefix(cls._CGROUP_V2_PREFIX)
                for line in lines
                if line.startswith(cls._CGROUP_V2_PREFIX)
            ),
            None,
        )
        return None if own is None else root / own.lstrip("/")

    @classmethod
    def _delegated_parent(cls, own: Path, root: Path) -> Path | None:
        """Check delegation without leaving the current cgroup boundary.

        Returns:
            The current group if it delegates both controllers.

        """
        if not own.is_relative_to(root):
            return None
        try:
            available = (own / cls._SUBTREE_CONTROL).read_text(encoding="utf-8").split()
        except FileNotFoundError:
            return None
        return (
            own
            if all(name in available for name in cls._REQUIRED_CONTROLLERS)
            else None
        )

    @classmethod
    def _enter_cgroup(
        cls,
        parent: Path,
        request: p.Cli.ProcessCapRequest,
    ) -> p.Result[Path]:
        """Create the capped cgroup under ``parent`` and move this process in.

        Returns:
            The created cgroup, with this process inside it.

        """
        cls._retire_dead_groups(parent)
        group = parent / cls._GROUP_NAME.format(pid=os.getpid())
        period = cls._CPU_PERIOD_USEC
        required = (
            (cls._CPU_MAX, f"{request.cpu_percent * period // 100} {period}"),
            (cls._MEMORY_MAX, str(request.memory_bytes)),
        )
        # Each courtesy limit belongs to a controller this owner does not
        # require: swap accounting and the io controller may be absent, and
        # refusing the whole cap over one of them would fail on the wrong
        # thing. A file that IS present must take its value.
        courtesy = [
            (cls._CPU_WEIGHT, cls._LOWEST_CPU_WEIGHT) if request.lowest_share else None,
            (cls._IO_WEIGHT, cls._LOWEST_IO_WEIGHT) if request.lowest_share else None,
            (cls._SWAP_MAX, cls._NO_SWAP) if request.deny_swap else None,
        ]
        try:
            group.mkdir(exist_ok=True)
            # Every limit lands before the process does, so the tree is never
            # briefly uncapped inside its own cgroup.
            for name, value in required:
                (group / name).write_text(value, encoding="utf-8")
            for limit in courtesy:
                if limit is not None and (target := group / limit[0]).exists():
                    target.write_text(limit[1], encoding="utf-8")
            (group / cls._PROCS).write_text(str(os.getpid()), encoding="utf-8")
        except OSError as error:
            return r[Path].fail(
                f"cgroup v2 cap at {group} could not be applied: {error}",
                exception=error,
            )
        # The group outlives this process unless it leaves and the kernel
        # confirms it is empty; a group holding another run's process is never
        # a candidate, because only this run's own group is named here.
        atexit.register(cls._retire_group, group, parent)
        return r[Path].ok(group)

    @classmethod
    def _retire_dead_groups(cls, parent: Path) -> None:
        """Remove groups whose owning process no longer exists.

        A group of a live run is skipped by its pid, so two concurrent caps
        never race for the same directory; only the ones a finished run left
        behind are collected. The kernel refuses a non-empty group, so a pid
        that was reused still keeps its group intact.

        """
        for group in parent.glob(cls._GROUP_PATTERN):
            owner = group.name.removeprefix(cls._GROUP_PREFIX).removesuffix(
                cls._GROUP_SUFFIX
            )
            if not owner.isdigit() or Path(f"/proc/{owner}").exists():
                continue
            with contextlib.suppress(OSError):
                group.rmdir()

    @classmethod
    def _retire_group(cls, group: Path, parent: Path) -> None:
        """Best-effort removal of this run's group after the process ends.

        Moving back to the delegating parent is what makes the group empty;
        the parent refuses processes when it still distributes to children,
        and that refusal is expected, not an error worth reporting.

        """
        with contextlib.suppress(OSError):
            (parent / cls._PROCS).write_text(str(os.getpid()), encoding="utf-8")
        with contextlib.suppress(OSError):
            group.rmdir()

    @classmethod
    def _cgroup_enforced(cls, group: Path, request: p.Cli.ProcessCapRequest) -> bool:
        """Read back the ceiling from the kernel rather than trusting the write.

        Returns:
            Whether this cgroup now carries the requested CPU and memory.

        """
        try:
            quota, period = (group / cls._CPU_MAX).read_text(encoding="utf-8").split()
            memory = (group / cls._MEMORY_MAX).read_text(encoding="utf-8").strip()
        except (OSError, ValueError):
            return False
        return (
            int(quota) * 100 == request.cpu_percent * int(period)
            and int(memory) == request.memory_bytes
        )

    @classmethod
    def apply_self_cap(
        cls,
        request: p.Cli.ProcessCapRequest,
        *,
        cgroup_root: Path | None = None,
    ) -> p.Result[p.Cli.ProcessCapReport]:
        """Bound this process and everything it spawns by ``request``.

        ``cgroup_root`` repoints the cgroup v2 hierarchy so a caller can prove
        the capability-absent path against a fixture tree; production leaves it
        unset and reads the real one.

        Returns:
            What the platform applied. A failure means the platform HAS the
            capability and could not apply it; absence is reported, not failed.

        """
        environment = cls._apply_portable(request)
        root = cgroup_root or Path(cls._CGROUP_ROOT)
        own = cls._own_cgroup(root)
        parent = None if own is None else cls._delegated_parent(own, root)
        if parent is None:
            return r[p.Cli.ProcessCapReport].ok(
                m.Cli.ProcessCapReport(
                    mechanism="portable",
                    enforced=False,
                    detail=cls._absent_detail(own),
                    environment=environment,
                )
            )
        entered = cls._enter_cgroup(parent, request)
        if entered.failure:
            return r[p.Cli.ProcessCapReport].from_failure(entered)
        if not cls._cgroup_enforced(entered.value, request):
            return r[p.Cli.ProcessCapReport].fail(
                f"cgroup v2 cap at {entered.value} was written but is not in "
                f"effect ({request.cpu_percent}% / {request.memory_bytes} B)",
            )
        return r[p.Cli.ProcessCapReport].ok(
            m.Cli.ProcessCapReport(
                mechanism="cgroup2",
                enforced=True,
                detail=f"cgroup v2 cap at {entered.value}",
                environment=environment,
            )
        )

    @classmethod
    def _absent_detail(cls, own: Path | None) -> str:
        """Name why no kernel ceiling exists, in the caller's own terms.

        Returns:
            One readable line.

        """
        if sys.platform == "win32":
            return "Windows: no cgroup hierarchy; portable limits only"
        if sys.platform == "darwin":
            return "macOS: no cgroup hierarchy; portable limits only"
        if own is None:
            return "no unified cgroup v2 hierarchy (cgroup v1 or none)"
        return f"{own} does not delegate {' and '.join(cls._REQUIRED_CONTROLLERS)}"


__all__: list[str] = ["FlextCliUtilitiesRuntimeProcessCap"]
