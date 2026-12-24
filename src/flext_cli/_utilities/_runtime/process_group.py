"""Portable process-group lifecycle primitives for ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import platform
import signal
from collections.abc import MutableSequence
from contextlib import suppress
from pathlib import Path
from typing import TYPE_CHECKING

from flext_core import r

from flext_cli._utilities._runtime import (
    FlextCliUtilitiesRuntimeDarwinProcessGroup,
    FlextCliUtilitiesRuntimeWindowsJobStart,
    FlextCliUtilitiesRuntimeWindowsJobState,
)

if TYPE_CHECKING:
    from flext_cli import p


class FlextCliUtilitiesRuntimeProcessGroup(
    FlextCliUtilitiesRuntimeDarwinProcessGroup,
    FlextCliUtilitiesRuntimeWindowsJobStart,
    FlextCliUtilitiesRuntimeWindowsJobState,
):
    """Own POSIX process groups and Windows kill-on-close Job Objects."""

    @classmethod
    def _process_boundary_empty(
        cls,
        process_group_id: int,
        job_handle: int,
    ) -> p.Result[bool]:
        """Prove the owned group/Job has no active members.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        if os.name == "nt":
            return cls.windows_job_active_count(job_handle).map(
                lambda active_count: active_count == 0,
            )
        try:
            if platform.system() == "Darwin":
                return r[bool].ok(
                    cls._darwin_process_group_exited(process_group_id),
                )
            if platform.system() == "Linux":
                return r[bool].ok(
                    cls._linux_process_group_exited(process_group_id),
                )
            os.killpg(process_group_id, 0)
        except ProcessLookupError:
            return r[bool].ok(value=True)
        except OSError as exc:
            return r[bool].fail(f"process-group probe failed: {exc}", exception=exc)
        return r[bool].ok(value=False)

    @classmethod
    def _linux_process_group_exited(cls, process_group_id: int) -> bool:
        """Tell whether the group holds no live member.

        The kernel answers for a group that is gone, without a scan of every
        host process: its ``ProcessLookupError`` reaches the caller.
        ADR-039: an exited member that its parent has not reaped yet
        (state Z) holds no execution.

        Returns:
            Whether every remaining member, if any, has exited.

        """
        with suppress(PermissionError):
            os.killpg(process_group_id, 0)
        return all(
            state == "Z"
            for _pid, state, _ppid in cls._linux_group_members(process_group_id)
        )

    @staticmethod
    def _linux_group_members(
        process_group_id: int,
    ) -> tuple[tuple[str, str, str], ...]:
        """Read every ``/proc`` task of one process group with its kernel state.

        Returns:
            ``(pid, state, ppid)`` per member; ``state=Z`` is an exited member
            awaiting its reaper, any other state a live task.

        """
        Path("/proc/self/stat").read_bytes()
        members: MutableSequence[tuple[str, str, str]] = []
        for stat in Path("/proc").glob("[0-9]*/stat"):
            try:
                fields = (
                    stat
                    .read_text(encoding="utf-8", errors="replace")
                    .rpartition(")")[2]
                    .split()
                )
                group = int(fields[2])
            except (OSError, IndexError, ValueError):
                # Why: a process that exits during the scan leaves no readable
                # or a truncated stat line; it is no longer a member.
                continue
            if group == process_group_id:
                members.append((stat.parent.name, fields[0], fields[1]))
        return tuple(members)

    @classmethod
    def _process_boundary_members(cls, process_group_id: int) -> str:
        """Name each member still in the owned group, with its kernel state.

        Platforms without the ``/proc`` process table name no member.

        Returns:
            ``pid=<pid> state=<state> ppid=<ppid>`` per member, comma-separated.

        """
        if not Path("/proc/self/stat").exists():
            return ""
        return ", ".join(
            f"pid={pid} state={state} ppid={ppid}"
            for pid, state, ppid in cls._linux_group_members(process_group_id)
        )

    @staticmethod
    def _pipe_holder_pids(process: p.Cli.ProcessHandle) -> tuple[int, ...]:
        """Name every other process that still holds the child's output pipes.

        Matches ``/proc/<pid>/fd`` links against the pipe identity of the
        child's stdout and stderr. Platforms without that process table, or a
        holder that exits during the scan, name no holder.

        Returns:
            The sorted holder process ids, excluding this process and the root.

        """
        links: set[str] = set()
        for stream in (process.stdout, process.stderr):
            try:
                if stream is not None:
                    links.add(f"pipe:[{os.fstat(stream.fileno()).st_ino}]")
            except (OSError, ValueError):
                continue
        holders: set[int] = set()
        for descriptor in Path("/proc").glob("[0-9]*/fd/*"):
            try:
                holder = int(descriptor.parent.parent.name)
                if holder not in {os.getpid(), process.pid} and (
                    str(descriptor.readlink()) in links
                ):
                    holders.add(holder)
            except OSError:
                # Why: a process or descriptor that disappears during the scan
                # is no longer a holder.
                continue
        return tuple(sorted(holders))

    @classmethod
    def _signal_process_tree_windows(
        cls,
        process: p.Cli.ProcessHandle,
        job_handle: int,
        tree_signal: p.Cli.ProcessTreeSignal,
    ) -> p.Result[bool]:
        """Signal one owned process tree through the Windows Job Object.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        if not tree_signal.force and tree_signal.signal_number == signal.SIGINT:
            process.send_signal(int(getattr(signal, "CTRL_BREAK_EVENT", signal.SIGINT)))
            return r[bool].ok(value=True)
        terminate_error = cls._windows_job_terminate(
            job_handle,
            128 + abs(tree_signal.signal_number),
        )
        if terminate_error is not None:
            return r[bool].fail(terminate_error)
        return r[bool].ok(value=True)

    @classmethod
    def _signal_permission_result(
        cls,
        process: p.Cli.ProcessHandle,
        error: PermissionError,
    ) -> p.Result[bool]:
        """Check Darwin's zombie-only group before reporting a signal denial.

        Returns:
            Success for an exited Darwin group, or the causal signal/probe failure.

        """
        # XNU killpg excludes zombies and returns EPERM if none are live.
        # Confirm that state; cleanup still waits for every PID to be reaped.
        if platform.system() == "Darwin":
            try:
                if cls._darwin_process_group_exited(process.pid):
                    return r[bool].ok(value=True)
            except OSError as probe_error:
                return r[bool].fail(
                    f"process-tree state error: {probe_error}",
                    exception=probe_error,
                )
        return r[bool].fail(f"process-tree signal error: {error}", exception=error)

    @classmethod
    def _signal_process_tree(
        cls,
        process: p.Cli.ProcessHandle,
        job_handle: int,
        tree_signal: p.Cli.ProcessTreeSignal,
    ) -> p.Result[bool]:
        """Signal the complete owned process tree.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        if os.name == "nt":
            return cls._signal_process_tree_windows(process, job_handle, tree_signal)
        try:
            os.killpg(
                process.pid,
                signal.SIGKILL if tree_signal.force else tree_signal.signal_number,
            )
        except ProcessLookupError:
            return r[bool].ok(value=True)
        except PermissionError as exc:
            return cls._signal_permission_result(process, exc)
        except (OSError, ValueError) as exc:
            return r[bool].fail(f"process-tree signal error: {exc}", exception=exc)
        return r[bool].ok(value=True)


__all__: list[str] = ["FlextCliUtilitiesRuntimeProcessGroup"]
