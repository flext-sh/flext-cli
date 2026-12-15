"""Behavioral tests for ``u.Cli`` runtime command execution and output model.

Exercises the public contract of ``FlextCliUtilitiesCli`` — ``u.Cli.run`` and
``u.Cli.run`` with FILE output — through their observable ``r[T]`` outcomes
and file side effects, plus the ``m.Cli.CommandOutput`` model's public state.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import signal
import sys
from typing import TYPE_CHECKING

import flext_infra
import pytest

import tests
from tests import c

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
        outcome = tests.m.Cli.ProcessOutcome(
            raw_return_code=exit_code,
            timed_out=False,
            forwarded_signal=None,
        )
        output = tests.m.Cli.CommandOutput(
            stdout=stdout, stderr=stderr, outcome=outcome
        )

        # Assert — public fields and model_dump round-trip
        tests.tm.that(output.stdout, eq=stdout)
        tests.tm.that(output.stderr, eq=stderr)
        tests.tm.that(output.outcome.raw_return_code, eq=exit_code)
        tests.tm.that(output.exit_code, eq=exit_code)
        binary = tests.m.Cli.CommandBytesOutput(outcome=outcome)
        tests.tm.that(binary.exit_code, eq=exit_code)
        dumped = output.model_dump()
        tests.tm.that(dumped["stdout"], eq=stdout)
        tests.tm.that(dumped["stderr"], eq=stderr)
        tests.tm.that(dumped["outcome"]["raw_return_code"], eq=exit_code)

    @staticmethod
    def test_checked_returns_true_on_zero_exit() -> None:
        # Arrange / Act
        """Verify that checked u.Cli.run returns true on zero exit."""
        result = tests.u.Cli().run(["echo", "test"]).map(lambda _: True)

        # Assert
        tests.tm.ok(result)
        tests.tm.ok(result.value)

    @staticmethod
    @pytest.mark.parametrize("exit_code", [1, 2, 42])
    def test_checked_fails_with_error_naming_failure(exit_code: int) -> None:
        # Arrange / Act
        """Verify that checked u.Cli.run fails with error naming failure."""
        result = (
            tests.u.Cli().run(["sh", "-c", f"exit {exit_code}"]).map(lambda _: True)
        )

        # Assert — failure surfaces as typed error mentioning the failure
        tests.tm.fail(result)
        tests.tm.that(result.error, is_=str)
        tests.tm.that(tests.tm.not_none(result.error).lower(), has="failed")
        tests.tm.that(result.error_code, eq=c.Cli.ERROR_CODE_PROCESS_EXIT)
        tests.tm.that(
            result.error_data,
            eq={
                c.Cli.PROCESS_EXIT_CODE_KEY: exit_code,
                c.Cli.PROCESS_TIMED_OUT_KEY: False,
                c.Cli.PROCESS_FORWARDED_SIGNAL_KEY: None,
            },
        )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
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
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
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
        result = tests.u.Cli.run([sys.executable, str(script)])

        tests.tm.fail(result)
        tests.tm.that(
            tests.tm.not_none(result.error).endswith(f": {expected}"), truth=True
        )
        tests.tm.that(result.error_code, eq=c.Cli.ERROR_CODE_PROCESS_EXIT)
        outcome = tests.tm.not_none(result.error_data)
        tests.tm.that(outcome[c.Cli.PROCESS_EXIT_CODE_KEY], eq=7)
        tests.tm.that(outcome[c.Cli.PROCESS_TIMED_OUT_KEY], eq=False)
        tests.tm.that(outcome[c.Cli.PROCESS_FORWARDED_SIGNAL_KEY], eq=None)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    @pytest.mark.parametrize("checked", [False, True])
    @pytest.mark.parametrize(
        ("script", "exception_type", "error"),
        [
            (
                "import os; os.write(1, b'\\xff'); raise SystemExit(7)",
                UnicodeDecodeError,
                "non-UTF-8",
            ),
            (None, FileNotFoundError, "execution error"),
        ],
        ids=("decode", "spawn"),
    )
    def test_run_preserves_native_failure(
        tmp_path: Path,
        script: str | None,
        exception_type: type[Exception],
        error: str,
        *,
        checked: bool,
    ) -> None:
        """Native failures keep their cause and never become terminal-exit codes."""
        command = (
            (sys.executable, "-c", script)
            if script is not None
            else (str(tmp_path / "missing-executable"),)
        )
        result = (
            tests.u.Cli.run(command).map(lambda _: True)
            if checked
            else tests.u.Cli.run(command)
        )

        tests.tm.fail(result, has=error)
        tests.tm.that(result.error_code, none=True)
        tests.tm.that(result.error_data, none=True)
        cause = tests.tm.instance(result.exception, exception_type)
        tests.tm.that(cause.__traceback__, ne=None)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    @flext_infra.FlextInfraTestRunner.nodes.mark.skipif(
        os.name == "nt", reason="Requires native POSIX signals"
    )
    def test_completed_signal_differs_from_failed_flush() -> None:
        """Identical SIGTERM facts distinguish child completion from failed cleanup."""
        command = (
            sys.executable,
            "-c",
            "import os, signal; os.kill(os.getpid(), signal.SIGTERM)",
        )
        completed = tests.u.Cli.run(command)
        failed_flush = tests.u.Cli.run(
            command,
            tests.m.Cli.RunRequest(
                check=False, output=c.Cli.ProcessOutputMode.FILE, output_file=os.devnull
            ),
        ).map(lambda output: output.outcome)

        tests.tm.fail(completed)
        tests.tm.fail(failed_flush, has="durable log flush error")
        tests.tm.that(completed.error_code, eq=c.Cli.ERROR_CODE_PROCESS_EXIT)
        tests.tm.that(failed_flush.error_code, none=True)
        outcome = {
            c.Cli.PROCESS_EXIT_CODE_KEY: -signal.SIGTERM,
            c.Cli.PROCESS_TIMED_OUT_KEY: False,
            c.Cli.PROCESS_FORWARDED_SIGNAL_KEY: None,
        }
        tests.tm.that(completed.error_data, eq=outcome)
        tests.tm.that(failed_flush.error_data, eq=outcome)

    @staticmethod
    def test_file_output_writes_stdout_and_returns_zero(tmp_path: Path) -> None:
        # Arrange
        """Verify that FILE-output u.Cli.run writes stdout and returns zero."""
        output_file = tmp_path / "output.txt"

        # Act
        result = (
            tests.u
            .Cli()
            .run(
                ["echo", "hello"],
                tests.m.Cli.RunRequest(
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=output_file,
                ),
            )
            .map(lambda output: output.outcome)
        )

        # Assert — return value is the return code; file holds the output
        tests.tm.ok(result)
        tests.tm.that(result.value.raw_return_code, eq=0)
        tests.tm.ok(output_file.exists())
        tests.tm.that(output_file.read_text(), has="hello")

    @staticmethod
    def test_file_output_returns_nonzero_returncode_as_success(
        tmp_path: Path,
    ) -> None:
        # Arrange
        """Verify that FILE-output u.Cli.run returns nonzero returncode as success."""
        output_file = tmp_path / "output.txt"

        # Act — a nonzero exit is a completed run, not an error channel
        result = (
            tests.u
            .Cli()
            .run(
                ["sh", "-c", "exit 7"],
                tests.m.Cli.RunRequest(
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=output_file,
                ),
            )
            .map(lambda output: output.outcome)
        )

        # Assert
        tests.tm.ok(result)
        tests.tm.that(result.value.raw_return_code, eq=7)
        tests.tm.ok(output_file.exists())

    @staticmethod
    def test_file_output_creates_missing_parent_directories(
        tmp_path: Path,
    ) -> None:
        # Arrange — nested path whose parents do not yet exist
        """Verify that FILE-output u.Cli.run creates missing parent directories."""
        output_file = tmp_path / "nested" / c.MergeStrategy.DEEP / "output.txt"

        # Act
        result = (
            tests.u
            .Cli()
            .run(
                ["echo", "nested"],
                tests.m.Cli.RunRequest(
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=output_file,
                ),
            )
            .map(lambda output: output.outcome)
        )

        # Assert
        tests.tm.ok(result)
        tests.tm.ok(output_file.exists())
        tests.tm.that(output_file.read_text(), has="nested")

    @staticmethod
    def test_file_output_fails_with_timeout_error_on_slow_command(
        tmp_path: Path,
    ) -> None:
        # Arrange
        """Verify FILE-output u.Cli.run times out on a slow command."""
        output_file = tmp_path / "output.txt"

        # Act
        result = (
            tests.u
            .Cli()
            .run(
                ["sleep", "10"],
                tests.m.Cli.RunRequest(
                    timeout=1,
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=output_file,
                ),
            )
            .map(lambda output: output.outcome)
        )

        # Assert
        tests.tm.ok(result)
        tests.tm.ok(result.value.timed_out)

    @staticmethod
    def test_file_output_fails_with_execution_error_on_unwritable_target(
        tmp_path: Path,
    ) -> None:
        """Verify FILE-output u.Cli.run fails on an unwritable target.

        The target's parent is a regular file, so opening it fails for any
        user, root included.
        """
        # Arrange
        blocker = tmp_path / "blocker"
        blocker.write_text("not a directory", encoding="utf-8")
        output_file = blocker / "output.txt"

        # Act
        result = (
            tests.u
            .Cli()
            .run(
                ["echo", "test"],
                tests.m.Cli.RunRequest(
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=output_file,
                ),
            )
            .map(lambda output: output.outcome)
        )

        # Assert
        tests.tm.fail(result)
        tests.tm.that(result.error, is_=str)
        tests.tm.that(tests.tm.not_none(result.error).lower(), has="execution error")

    @staticmethod
    def test_file_output_fails_with_execution_error_on_invalid_env(
        tmp_path: Path,
    ) -> None:
        # Arrange — NUL byte in an env value raises ValueError inside subprocess
        """Verify FILE-output u.Cli.run fails on an invalid env."""
        output_file = tmp_path / "output.txt"

        # Act
        result = (
            tests.u
            .Cli()
            .run(
                ["echo", "test"],
                tests.m.Cli.RunRequest(
                    env={"BAD": "x\0y"},
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=output_file,
                ),
            )
            .map(lambda output: output.outcome)
        )

        # Assert
        tests.tm.fail(result)
        tests.tm.that(result.error, is_=str)
        tests.tm.that(tests.tm.not_none(result.error).lower(), has="execution error")
