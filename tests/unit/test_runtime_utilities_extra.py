"""Behavioral tests for ``u.Cli`` runtime command execution and output model.

Exercises the public contract of ``FlextCliUtilitiesCli`` — ``run_checked`` and
``run_to_file`` — through their observable ``r[T]`` outcomes and file side
effects, plus the ``m.Cli.CommandOutput`` model's public state.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

import pytest

from tests import c, m, tm, u

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliUtilitiesRuntimeExtra:
    """Public-contract behavior for ``u.Cli`` runtime helpers and output model."""

    @staticmethod
    @pytest.mark.parametrize(
        ("stdout", "stderr", "exit_code"),
        [
            ("out", "err", 0),
            ("", "", 0),
            ("data", "warning", 2),
            ("", "", -15),
            ("  out\n", "\twarning\n", 0),
        ],
    )
    def test_command_output_exposes_constructor_values_via_public_state(
        stdout: str,
        stderr: str,
        exit_code: int,
    ) -> None:
        # Arrange / Act
        """Verify that command output exposes constructor values via public state."""
        outcome = m.Cli.ProcessOutcome(
            raw_return_code=exit_code,
            timed_out=False,
            forwarded_signal=None,
        )
        output = m.Cli.CommandOutput(stdout=stdout, stderr=stderr, outcome=outcome)

        # Assert — public fields and model_dump round-trip
        tm.that(output.stdout, eq=stdout)
        tm.that(output.stderr, eq=stderr)
        tm.that(output.outcome.raw_return_code, eq=exit_code)
        tm.that(output.exit_code, eq=exit_code)
        binary = m.Cli.CommandBytesOutput(outcome=outcome)
        tm.that(binary.exit_code, eq=exit_code)
        dumped = output.model_dump()
        tm.that(dumped["stdout"], eq=stdout)
        tm.that(dumped["stderr"], eq=stderr)
        tm.that(dumped["outcome"]["raw_return_code"], eq=exit_code)

    @staticmethod
    def test_run_checked_returns_true_on_zero_exit() -> None:
        # Arrange / Act
        """Verify that run checked returns true on zero exit."""
        result = u.Cli().run_checked(["echo", "test"])

        # Assert
        tm.ok(result)
        tm.ok(result.value)

    @staticmethod
    @pytest.mark.parametrize("exit_code", [1, 2, 42])
    def test_run_checked_fails_with_error_naming_failure(exit_code: int) -> None:
        # Arrange / Act
        """Verify that run checked fails with error naming failure."""
        result = u.Cli().run_checked(["sh", "-c", f"exit {exit_code}"])

        # Assert — failure surfaces as typed error mentioning the failure
        tm.fail(result)
        tm.that(result.error, is_=str)
        tm.that(tm.not_none(result.error).lower(), has="failed")

    @staticmethod
    @c.Tests.MARK.parametrize(
        ("stdout", "stderr", "expected"),
        [
            (
                "captured stdout\n",
                "captured stderr\n",
                "captured stderr\ncaptured stdout",
            ),
            ("captured stdout\n", "", "captured stdout"),
            ("", "captured stderr\n", "captured stderr"),
            ("captured stdout\n", " \t\n", "captured stdout"),
        ],
        ids=("both", "stdout", "stderr", "blank-stderr"),
    )
    def test_run_failure_preserves_captured_diagnostics(
        tmp_path: Path,
        stdout: str,
        stderr: str,
        expected: str,
    ) -> None:
        """A failing child retains both streams in order and its typed outcome."""
        script = tmp_path / "child.py"
        script.write_text(
            "import sys\n"
            f"sys.stdout.write({stdout!r})\n"
            f"sys.stderr.write({stderr!r})\n"
            "sys.exit(7)\n",
            encoding=c.DEFAULT_ENCODING,
        )
        result = u.Cli.run([sys.executable, str(script)])

        tm.fail(result)
        tm.that(tm.not_none(result.error).endswith(f": {expected}"), truth=True)
        outcome = tm.not_none(result.error_data)
        tm.that(outcome[c.Cli.PROCESS_EXIT_CODE_KEY], eq=7)
        tm.that(outcome[c.Cli.PROCESS_TIMED_OUT_KEY], eq=False)
        tm.that(outcome[c.Cli.PROCESS_FORWARDED_SIGNAL_KEY], eq=None)

    @staticmethod
    def test_run_to_file_writes_stdout_and_returns_zero(tmp_path: Path) -> None:
        # Arrange
        """Verify that run to file writes stdout and returns zero."""
        output_file = tmp_path / "output.txt"

        # Act
        result = u.Cli().run_to_file(["echo", "hello"], output_file)

        # Assert — return value is the return code; file holds the output
        tm.ok(result)
        tm.that(result.value.raw_return_code, eq=0)
        tm.ok(output_file.exists())
        tm.that(output_file.read_text(), has="hello")

    @staticmethod
    def test_run_to_file_returns_nonzero_returncode_as_success(
        tmp_path: Path,
    ) -> None:
        # Arrange
        """Verify that run to file returns nonzero returncode as success."""
        output_file = tmp_path / "output.txt"

        # Act — a nonzero exit is a completed run, not an error channel
        result = u.Cli().run_to_file(["sh", "-c", "exit 7"], output_file)

        # Assert
        tm.ok(result)
        tm.that(result.value.raw_return_code, eq=7)
        tm.ok(output_file.exists())

    @staticmethod
    def test_run_to_file_creates_missing_parent_directories(
        tmp_path: Path,
    ) -> None:
        # Arrange — nested path whose parents do not yet exist
        """Verify that run to file creates missing parent directories."""
        output_file = tmp_path / "nested" / c.MergeStrategy.DEEP / "output.txt"

        # Act
        result = u.Cli().run_to_file(["echo", "nested"], output_file)

        # Assert
        tm.ok(result)
        tm.ok(output_file.exists())
        tm.that(output_file.read_text(), has="nested")

    @staticmethod
    def test_run_to_file_fails_with_timeout_error_on_slow_command(
        tmp_path: Path,
    ) -> None:
        # Arrange
        """Verify that run to file fails with timeout error on slow command."""
        output_file = tmp_path / "output.txt"

        # Act
        result = u.Cli().run_to_file(["sleep", "10"], output_file, timeout=1)

        # Assert
        tm.ok(result)
        tm.ok(result.value.timed_out)

    @staticmethod
    def test_run_to_file_fails_with_execution_error_on_unwritable_target(
        tmp_path: Path,
    ) -> None:
        # Arrange — read-only directory makes opening the output file fail
        """Verify that run to file fails with execution error on unwritable target."""
        readonly_dir = tmp_path / "readonly"
        readonly_dir.mkdir()
        readonly_dir.chmod(0o444)
        output_file = readonly_dir / "output.txt"
        try:
            # Act
            result = u.Cli().run_to_file(["echo", "test"], output_file)

            # Assert
            tm.fail(result)
            tm.that(result.error, is_=str)
            tm.that(tm.not_none(result.error).lower(), has="execution error")
        finally:
            readonly_dir.chmod(0o755)

    @staticmethod
    def test_run_to_file_fails_with_execution_error_on_invalid_env(
        tmp_path: Path,
    ) -> None:
        # Arrange — NUL byte in an env value raises ValueError inside subprocess
        """Verify that run to file fails with execution error on invalid env."""
        output_file = tmp_path / "output.txt"

        # Act
        result = u.Cli().run_to_file(
            ["echo", "test"],
            output_file,
            options=m.Cli.ProcessOptions(env={"BAD": "x\0y"}),
        )

        # Assert
        tm.fail(result)
        tm.that(result.error, is_=str)
        tm.that(tm.not_none(result.error).lower(), has="execution error")
