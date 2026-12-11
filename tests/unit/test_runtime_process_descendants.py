"""Normal-exit descendant containment contract.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import sys
import time
from typing import TYPE_CHECKING, ClassVar, override

from flext_cli import FlextCliUtilitiesCli
from tests import c, m, p, tm, u

if TYPE_CHECKING:
    from pathlib import Path


pytestmark = [c.Tests.MARK.slow]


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


class TestsFlextCliRuntimeProcessDescendants:
    """Prove root completion is not mistaken for boundary completion."""

    @staticmethod
    def test_normal_root_exit_leaves_no_descendant(tmp_path: Path) -> None:
        """A descendant alive when the root exits is gone when the run returns.

        The descendant announces its identity over a pipe and then blocks
        forever; the root reads that line (a blocking read, no polling),
        records it, and exits. Only containment can end the descendant, so
        its absence from the process table after ``u.Cli.run`` with FILE
        output returns is the observable proof.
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
        tm.fail(_process_exists(child_pid))
        if os.name != "nt":
            with u.Tests.raises(ProcessLookupError):
                os.killpg(process_group, 0)

    @staticmethod
    def test_windows_job_reports_zero_active_processes(tmp_path: Path) -> None:
        """Test windows job reports zero active processes."""
        TestsFlextCliObservedWindowsCli.active_counts.clear()
        result = TestsFlextCliObservedWindowsCli.run(
            [sys.executable, "-c", "import time;time.sleep(30)"],
            m.Cli.RunRequest(
                deadline=m.Cli.ProcessDeadline(
                    expires_at_monotonic=time.monotonic() + 1.2,
                    termination_grace_seconds=0.6,
                ),
                check=False,
                output=c.Cli.ProcessOutputMode.FILE,
                output_file=tmp_path / "windows-job.log",
            ),
        ).map(lambda output: output.outcome)

        tm.ok(result)
        tm.ok(result.value.timed_out)
        tm.that(result.value.raw_return_code, lt=0)
        if os.name == "nt":
            tm.that(TestsFlextCliObservedWindowsCli.active_counts, empty=False)
            tm.that(TestsFlextCliObservedWindowsCli.active_counts[-1], eq=0)
            return
        active_count = FlextCliUtilitiesCli.windows_job_active_count(0)
        tm.ok(active_count.success)
        tm.that(active_count.value, eq=0)
        tm.that(TestsFlextCliObservedWindowsCli.active_counts, empty=True)
