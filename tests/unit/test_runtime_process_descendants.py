"""Normal-exit descendant containment contract.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path
from typing import ClassVar, override

import flext_infra

import tests
from flext_cli import FlextCliUtilitiesCli
from tests import c, p

pytestmark = [flext_infra.FlextInfraTestRunner.nodes.mark.slow]


class TestsFlextCliObservedWindowsCli(FlextCliUtilitiesCli):
    """CLI utilities double recording each Windows job active-count query."""

    active_counts: ClassVar[list[int]] = []

    @classmethod
    @override
    def windows_job_active_count(cls, job_handle: int) -> p.Result[int]:
        result: p.Result[int] = super().windows_job_active_count(job_handle)
        if result.success:
            cls.active_counts.append(result.value)
        return result


def _process_exists(process_id: int) -> bool:
    exists = True
    try:
        os.kill(process_id, 0)
    except OSError:
        exists = False
    return exists


def _linux_live_states(*, process_id: int, process_group: int) -> tuple[str, ...]:
    """Kernel states of the process and of its group members that still run.

    ADR-039: an exited member awaiting its reaper (state ``Z``) is not live.

    Returns:
        The resulting ``tuple[str, ...]``.

    """
    states: list[str] = []
    for stat in Path("/proc").glob("[0-9]*/stat"):
        try:
            fields = stat.read_text(encoding="utf-8").rpartition(")")[2].split()
        except OSError:
            continue
        if fields[0] != "Z" and (
            int(stat.parent.name) == process_id or int(fields[2]) == process_group
        ):
            states.append(f"pid={stat.parent.name} state={fields[0]}")
    return tuple(states)


class TestsFlextCliRuntimeProcessDescendants:
    """Prove root completion is not mistaken for boundary completion."""

    @staticmethod
    def test_normal_root_exit_leaves_no_descendant(tmp_path: Path) -> None:
        """A descendant alive when the root exits no longer runs when the run returns.

        The descendant announces its identity over a pipe and then blocks
        forever; the root reads that line (a blocking read, no polling),
        records it, and exits. Only containment can end the descendant. On
        Linux the proof is that neither it nor any member of its group is
        live (ADR-039: an exited member awaiting its reaper counts as gone,
        whatever reaps it); elsewhere it is absent from the process table.
        """
        output_file = tmp_path / "normal-exit.log"
        process_info = tmp_path / "normal-process-info"
        child = (
            "import os,threading;"
            "print(os.getpid(),getattr(os,'getpgrp',lambda:0)(),flush=True);"
            "threading.Event().wait()"
        )
        parent = (
            "import pathlib,subprocess,sys;"
            f"child=subprocess.Popen([sys.executable,'-I','-S','-c',{child!r}],"
            "stdout=subprocess.PIPE);"
            "pathlib.Path(sys.argv[1]).write_bytes(child.stdout.readline())"
        )

        result = (
            FlextCliUtilitiesCli()
            .run(
                [sys.executable, "-I", "-S", "-c", parent, str(process_info)],
                tests.m.Cli.RunRequest(
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=output_file,
                ),
            )
            .map(lambda output: output.outcome)
        )

        tests.tm.ok(result)
        tests.tm.that(result.value.raw_return_code, eq=0)
        child_pid, process_group = (
            int(value) for value in process_info.read_text().split()
        )
        if sys.platform == "linux":
            tests.tm.that(
                _linux_live_states(process_id=child_pid, process_group=process_group),
                eq=(),
            )
            return
        tests.tm.fail(_process_exists(child_pid))
        if os.name != "nt":
            with flext_infra.FlextInfraTestRunner.nodes.raises(ProcessLookupError):
                os.killpg(process_group, 0)

    @staticmethod
    def test_windows_job_reports_zero_active_processes(tmp_path: Path) -> None:
        """Test windows job reports zero active processes."""
        TestsFlextCliObservedWindowsCli.active_counts.clear()
        result = TestsFlextCliObservedWindowsCli.run(
            [sys.executable, "-c", "import time;time.sleep(30)"],
            tests.m.Cli.RunRequest(
                deadline=tests.m.Cli.ProcessDeadline(
                    expires_at_monotonic=time.monotonic() + 1.2,
                    termination_grace_seconds=0.6,
                ),
                check=False,
                output=c.Cli.ProcessOutputMode.FILE,
                output_file=tmp_path / "windows-job.log",
            ),
        ).map(lambda output: output.outcome)

        tests.tm.ok(result)
        tests.tm.ok(result.value.timed_out)
        tests.tm.that(result.value.raw_return_code, lt=0)
        if os.name == "nt":
            tests.tm.that(TestsFlextCliObservedWindowsCli.active_counts, empty=False)
            tests.tm.that(TestsFlextCliObservedWindowsCli.active_counts[-1], eq=0)
            return
        active_count = FlextCliUtilitiesCli.windows_job_active_count(0)
        tests.tm.ok(active_count.success)
        tests.tm.that(active_count.value, eq=0)
        tests.tm.that(TestsFlextCliObservedWindowsCli.active_counts, empty=True)
