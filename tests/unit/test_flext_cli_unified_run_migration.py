# Copyright (c) 2026 FLEXT Team. All rights reserved.
# SPDX-License-Identifier: MIT
"""The migration rewrites only what it can prove, through its real command.

The codemod is a program: consumers run ``python -m
flext_cli._codemods.unified_run``. These tests drive exactly that command over
real files, so the assertions are the exit status, the rewritten source and the
report a person reads — never an internal visitor.
"""

from __future__ import annotations

import sys
from pathlib import Path

from flext_cli import u

_MODULE = "flext_cli._codemods.unified_run"

_HEADER = "from flext_cli import m, u\n"


class TestsFlextCliUnifiedRunMigration:
    """Every retired variant becomes a parameter, and nothing else changes."""

    @staticmethod
    def _run(
        source: str,
        tmp_path: Path,
        *extra: str,
        write: bool = True,
    ) -> tuple[bool, str, str]:
        """Run the migration over one file.

        Returns:
            Whether it exited zero, the resulting source and its stdout.

        """
        target = tmp_path / "caller.py"
        if write:
            target.write_text(source, encoding="utf-8")
        ran = u.Cli.run(
            [
                sys.executable,
                "-m",
                _MODULE,
                *extra,
                str(target),
            ],
            check=False,
        )
        assert ran.success, ran.error
        output = ran.value
        return (
            u.Cli.process_succeeded(output.outcome),
            target.read_text(encoding="utf-8"),
            output.stdout,
        )

    @staticmethod
    def test_each_variant_becomes_the_parameter_it_stood_for(tmp_path: Path) -> None:
        """The table is the contract: one name and at most one keyword."""
        source = _HEADER + (
            "u.Cli.run_raw(['a'])\n"
            "u.Cli.run_checked(['a'])\n"
            "u.Cli.run_live(['a'])\n"
            "u.Cli.run_bytes(['a'])\n"
            "u.Cli.run_to_file(['a'], 'out.log')\n"
            "u.Cli.process_start(['a'])\n"
            "u.Cli.capture(['a'])\n"
        )
        code, rewritten, _ = TestsFlextCliUnifiedRunMigration._run(source, tmp_path)
        assert code
        assert "run_raw" not in rewritten
        assert "u.Cli.run(['a'], check=False)" in rewritten
        assert """u.Cli.run(['a'], returns="ok")""" in rewritten
        assert "u.Cli.run(['a'], capture=False)" in rewritten
        assert """u.Cli.run(['a'], check=False, returns="bytes")""" in rewritten
        assert "u.Cli.run(['a'], output_file='out.log', check=False)" in rewritten
        assert """u.Cli.run(['a'], returns="process")""" in rewritten
        assert """u.Cli.run(['a'], returns="stdout")""" in rewritten

    @staticmethod
    def test_a_shadowed_receiver_is_reported_and_nothing_is_written(
        tmp_path: Path,
    ) -> None:
        """A local ``u`` is not the facade; the file must stay untouched."""
        source = "from somewhere import u\n\nu.Cli.run_raw(['a'])\n"
        code, unchanged, stdout = TestsFlextCliUnifiedRunMigration._run(
            source, tmp_path
        )
        assert not code
        assert unchanged == source
        assert "UNRECOGNIZED" in stdout

    @staticmethod
    def test_a_project_wrapper_keeps_its_own_contract(tmp_path: Path) -> None:
        """``u.AiHub.run_checked`` returns output, so it is not a variant."""
        source = "from ai_hub import u\n\nu.AiHub.run_checked(['a'])\n"
        code, unchanged, _ = TestsFlextCliUnifiedRunMigration._run(source, tmp_path)
        assert code
        assert unchanged == source

    @staticmethod
    def test_a_second_run_changes_nothing(tmp_path: Path) -> None:
        """The migration is idempotent, so a re-run is safe in any lane."""
        source = _HEADER + "u.Cli.run_raw(['a'])\n"
        TestsFlextCliUnifiedRunMigration._run(source, tmp_path)
        code, again, stdout = TestsFlextCliUnifiedRunMigration._run(
            source, tmp_path, write=False
        )
        assert code
        assert "0 call(s)" in stdout
        assert "check=False" in again
