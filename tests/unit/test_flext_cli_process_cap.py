# Copyright (c) 2026 FLEXT Team. All rights reserved.
# SPDX-License-Identifier: MIT
"""One declared ceiling, every platform, through the public cap owner.

The cap is the only place that knows how a Linux cgroup v2 hierarchy, a host
without one, macOS and Windows differ, so these tests drive it through its
public surface and read the kernel back rather than trusting a write. The
capability-absent path is proven against a fixture hierarchy, so it runs on
every platform including the ones that have no cgroup at all.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

from flext_cli import m, u

_CPU_PERCENT = 150
_MEMORY_BYTES = 7 * 1024**3
_NICE = 10
_JOBS = 4
_CPU_PERIOD = 100000


# The child applies the cap to itself and reports what the kernel holds, so
# the ceiling is proven where it is actually in effect instead of in the
# runner, which must stay uncapped for every later test.
_PROVE_IN_CHILD = f"""
import sys
from pathlib import Path
from flext_cli import m, u

applied = u.Cli.apply_self_cap(
    m.Cli.ProcessCapRequest(
        cpu_percent={_CPU_PERCENT},
        memory_bytes={_MEMORY_BYTES},
        nice={_NICE},
        max_parallel={_JOBS},
    )
)
if applied.failure:
    sys.stderr.write(applied.error or "")
    raise SystemExit(1)
report = applied.value
if not report.enforced:
    sys.stderr.write(report.detail)
    print(report.mechanism, report.enforced, 0, 0, 0)
    raise SystemExit(0)
own = Path("/proc/self/cgroup").read_text(encoding="utf-8").split("::")[1]
group = Path("/sys/fs/cgroup") / own.strip().lstrip("/")
quota, period = (group / "cpu.max").read_text(encoding="utf-8").split()
memory = (group / "memory.max").read_text(encoding="utf-8").strip()
print(report.mechanism, report.enforced, quota, period, memory)
"""


def _request(**overrides: object) -> m.Cli.ProcessCapRequest:
    declared: dict[str, object] = {
        "cpu_percent": _CPU_PERCENT,
        "memory_bytes": _MEMORY_BYTES,
        "nice": _NICE,
        "max_parallel": _JOBS,
    }
    declared.update(overrides)
    return m.Cli.ProcessCapRequest.model_validate(declared)


def _hierarchy(root: Path, *, delegates: str) -> Path:
    """Lay out a fixture cgroup v2 tree whose subtree delegates ``delegates``.

    Returns:
        The created root.

    """
    own = root / "user.slice" / "session.scope"
    own.mkdir(parents=True)
    for directory in (own, *own.parents):
        if directory.is_relative_to(root):
            control = directory / "cgroup.subtree_control"
            # The leaf a process sits in never delegates, exactly as a real
            # scope holding processes cannot.
            control.write_text("" if directory == own else delegates, encoding="utf-8")
    return root


class TestsFlextCliProcessCap:
    """The public cap: portable limits always, a kernel ceiling when offered."""

    @staticmethod
    def test_parallel_environment_caps_make_and_every_worker_pool() -> None:
        """A wider -j is replaced by one capped -j; other pools are set outright."""
        capped = u.Cli.parallel_environment(
            {"MAKEFLAGS": "-j 64 -k --jobs=9 -j8"},
            _JOBS,
        )

        assert capped["MAKEFLAGS"] == f"-k -j{_JOBS}"
        assert capped["PYTEST_XDIST_AUTO_NUM_WORKERS"] == str(_JOBS)
        assert capped["PREK_CONCURRENT_HOOKS"] == str(_JOBS)
        assert capped["RAYON_NUM_THREADS"] == str(_JOBS)
        assert capped["UV_THREADPOOL_SIZE"] == str(_JOBS)
        assert capped["PYTHON_CPU_COUNT"] == str(_JOBS)

    @staticmethod
    def test_a_host_without_a_delegated_subtree_reports_portable_not_failure(
        tmp_path: Path,
    ) -> None:
        """An absent capability is reported with its portable limits, never failed.

        Refusing here would make every capped verb unusable on macOS, on
        Windows and on a Linux host whose subtree delegates nothing.
        """
        root = _hierarchy(tmp_path / "cgroup", delegates="")

        applied = u.Cli.apply_self_cap(_request(), cgroup_root=root)

        assert applied.success, applied.error
        report = applied.value
        assert report.enforced is False
        assert report.mechanism == "portable"
        assert report.detail
        assert report.environment["PYTEST_XDIST_AUTO_NUM_WORKERS"] == str(_JOBS)

    @staticmethod
    def test_the_portable_limits_apply_even_without_a_kernel_ceiling(
        tmp_path: Path,
    ) -> None:
        """Parallelism reaches this process's environment on every platform."""
        root = _hierarchy(tmp_path / "cgroup", delegates="")

        applied = u.Cli.apply_self_cap(_request(max_parallel=2), cgroup_root=root)

        assert applied.success, applied.error
        assert os.environ["UV_THREADPOOL_SIZE"] == "2"
        assert os.environ["MAKEFLAGS"].split()[-1] == "-j2"

    @pytest.mark.skipif(
        sys.platform != "linux", reason="cgroup v2 exists only on Linux"
    )
    @staticmethod
    def test_a_delegated_subtree_puts_the_declared_ceiling_in_the_kernel() -> None:
        """The real host cap is read back from the kernel, not from the write.

        The cap moves the calling process into its cgroup, so the proof runs
        in a child: capping the test runner itself would leave every later
        test in this session bounded by these numbers.

        Skipped where the running session's subtree delegates nothing: that is
        the absent capability the sibling test already covers.
        """
        ran = u.Cli.run(
            [sys.executable, "-c", _PROVE_IN_CHILD], timeout=60, check=False
        )
        assert ran.success, ran.error
        proved = ran.value
        assert u.Cli.process_succeeded(proved.outcome), proved.stderr
        mechanism, enforced, quota, period, memory = proved.stdout.split()
        if enforced != "True":
            pytest.skip(proved.stderr.strip() or "no delegated subtree")

        assert mechanism == "cgroup2"
        assert int(quota) * 100 == _CPU_PERCENT * int(period)
        assert int(period) == _CPU_PERIOD
        assert int(memory) == _MEMORY_BYTES
