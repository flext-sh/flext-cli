"""Normal-exit descendant containment contract.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

from flext_infra import FlextInfraTestRunner

from tests import FlextCliUtilitiesCli, c, m, tm

pytestmark = [FlextInfraTestRunner.nodes.mark.slow]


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
                m.Cli.RunRequest(
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=output_file,
                ),
            )
            .map(lambda output: output.outcome)
        )

        tm.ok(result)
        tm.that(result.value.raw_return_code, eq=0)
        child_pid, process_group = (
            int(value) for value in process_info.read_text().split()
        )
        if sys.platform == "linux":
            tm.that(
                _linux_live_states(process_id=child_pid, process_group=process_group),
                eq=(),
            )
            return
        tm.fail(_process_exists(child_pid))
        if os.name != "nt":
            with FlextInfraTestRunner.nodes.raises(ProcessLookupError):
                os.killpg(process_group, 0)

    @staticmethod
    def test_expired_deadline_leaves_no_process(tmp_path: Path) -> None:
        """A process alive at its deadline no longer exists when the run returns."""
        process_info = tmp_path / "deadline-process-info"
        command = (
            "import os,pathlib,sys,threading;"
            "pathlib.Path(sys.argv[1]).write_text(str(os.getpid()));"
            "threading.Event().wait()"
        )

        result = FlextCliUtilitiesCli.run(
            [sys.executable, "-I", "-S", "-c", command, str(process_info)],
            m.Cli.RunRequest(
                deadline=m.Cli.ProcessDeadline(
                    expires_at_monotonic=time.monotonic() + 3,
                    termination_grace_seconds=0.6,
                ),
                check=False,
                output=c.Cli.ProcessOutputMode.FILE,
                output_file=tmp_path / "deadline.log",
            ),
        ).map(lambda output: output.outcome)

        tm.ok(result)
        tm.ok(result.value.timed_out)
        tm.that(result.value.raw_return_code, lt=0)
        tm.fail(_process_exists(int(process_info.read_text(encoding="utf-8"))))

    @staticmethod
    def test_absent_windows_job_has_no_active_process() -> None:
        """A null job handle counts zero active processes."""
        active_count = FlextCliUtilitiesCli.windows_job_active_count(0)
        tm.ok(active_count)
        tm.that(active_count.value, eq=0)
