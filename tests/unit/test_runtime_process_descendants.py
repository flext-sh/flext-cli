"""Owned process trees end on root exit and on deadline.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import csv
import os
import sys
import time
from pathlib import Path

import pytest

from tests import c, m, tm, u

pytestmark = [pytest.mark.slow]


class TestsFlextCliRuntimeProcessDescendants:
    """Prove root completion and deadline expiry both leave an empty boundary."""

    @staticmethod
    def _linux_live_states(process_id: int, process_group: int) -> tuple[str, ...]:
        """Read live members from the kernel, excluding exited zombies.

        Returns:
            The process IDs and states observed within the owned group.

        """
        states: list[str] = []
        for stat in Path("/proc").glob("[0-9]*/stat"):
            try:
                fields = stat.read_text(encoding="utf-8").rpartition(")")[2].split()
            except (FileNotFoundError, ProcessLookupError):
                continue
            if fields[0] != "Z" and (
                int(stat.parent.name) == process_id or int(fields[2]) == process_group
            ):
                states.append(f"pid={stat.parent.name} state={fields[0]}")
        return tuple(states)

    @classmethod
    @pytest.mark.parametrize("expire", [False, True], ids=("root-exit", "deadline"))
    def test_run_leaves_no_descendant(cls, tmp_path: Path, *, expire: bool) -> None:
        """Read the announced descendant's real state after the public run returns."""
        process_info = tmp_path / "process-info"
        fixture = (
            Path(__file__).resolve().parents[1]
            / "fixtures"
            / "process_owned_descendant.py"
        )
        deadline = (
            m.Cli.ProcessDeadline(
                expires_at_monotonic=time.monotonic() + 3,
                termination_grace_seconds=0.6,
            )
            if expire
            else None
        )
        outcome = tm.ok(
            u.Cli.run(
                [
                    sys.executable,
                    "-I",
                    "-S",
                    str(fixture),
                    "deadline" if expire else "root-exit",
                    str(process_info),
                ],
                m.Cli.RunRequest(
                    check=False,
                    deadline=deadline,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=tmp_path / "process.log",
                ),
            ).map(lambda output: output.outcome)
        )
        tm.that(outcome.timed_out, eq=expire)
        if expire:
            tm.that(outcome.raw_return_code, lt=0)
        else:
            tm.that(outcome.raw_return_code, eq=0)

        child_pid, process_group = (
            int(value) for value in process_info.read_text(encoding="utf-8").split()
        )
        if sys.platform == "linux":
            tm.that(cls._linux_live_states(child_pid, process_group), eq=())
        elif os.name == "nt":
            listing = tm.ok(
                u.Cli.run(
                    ["tasklist", "/FI", f"PID eq {child_pid}", "/FO", "CSV", "/NH"],
                    m.Cli.RunRequest(check=True),
                )
            )
            tm.fail(
                any(
                    len(row) > 1 and row[1] == str(child_pid)
                    for row in csv.reader(listing.stdout.splitlines())
                )
            )
        else:
            with pytest.raises(ProcessLookupError):
                os.killpg(process_group, 0)

    @staticmethod
    def test_absent_windows_job_has_no_active_processes() -> None:
        """A null job handle has no active processes."""
        tm.ok(u.Cli.windows_job_active_count(0), eq=0)
