"""Real Typer integration tests for the public flext-cli CLI facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import flext_infra

import flext_cli

# NOTE (multi-agent, mro-wkii.19.4): app creation owns the settings singleton.
import tests
from tests import c, p

if TYPE_CHECKING:
    from tests import t


class TestsFlextCliServiceAppExecution:
    """Covers application exit codes and failure messages."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("preserve_logging")
    def test_execute_app_handles_nonzero_int_result() -> None:
        """Convert a nonzero integer command result into a failed Result."""
        app = flext_cli.cli.create_app_with_common_params(
            name="int-app", help_text="Int app"
        )
        flext_cli.cli.register_command(
            app,
            name="return-two",
            help_text="Return int",
            command=lambda: 2,
        )

        result = flext_cli.cli.execute_app(
            app, prog_name="int-app", args=["return-two"]
        )

        tests.tm.fail(result)
        tests.tm.that(result.error, has="CLI exited with code 2")
        tests.tm.that(
            tests.tm.not_none(result.error_data)[c.Cli.PROCESS_EXIT_CODE_KEY],
            eq=2,
        )
        tests.tm.that(flext_cli.cli.finalize_result(result), eq=2)

    @staticmethod
    def test_execute_app_handles_typer_exit_zero_branch() -> None:
        """Normalize a real zero Typer exit into successful execution."""
        app = flext_cli.cli.create_app_with_common_params(
            name="zero-app", help_text="Zero app"
        )
        flext_cli.cli.register_command(
            app,
            name="exit-zero",
            help_text="Exit zero",
            command=lambda: flext_cli.cli.exit(code=0),
        )

        result = flext_cli.cli.execute_app(
            app, prog_name="zero-app", args=["exit-zero"]
        )

        tests.tm.ok(result)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("preserve_logging")
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize("exit_code", [1, 17])
    def test_execute_app_handles_typer_exit_nonzero_branch_real(exit_code: int) -> None:
        """Keep native status and metadata quiet until one terminal FATAL."""
        records: list[p.LoggingRecord] = []
        service = tests.FlextCli(
            runtime_settings=tests.settings.clone(
                log_level=c.LogLevel.INFO,
                debug=False,
                trace=False,
                async_logging=False,
            ),
            structlog_options=tests.m.StructlogOptions(
                async_logging=False, observers=(records.append,)
            ),
        )
        app = service.create_app_with_common_params(
            name="nonzero-app",
            help_text="Non-zero app",
        )
        service.register_command(
            app,
            name="exit-native",
            help_text="Exit with native status",
            command=lambda: service.exit(code=exit_code),
        )

        result = service.execute_app(app, prog_name="nonzero-app", args=["exit-native"])

        tests.tm.fail(result)
        tests.tm.that(
            result.error,
            has=c.Cli.ERR_EXIT_WITH_CODE.format(exit_code=exit_code),
        )
        tests.tm.that(result.error_code, eq="OPERATION_ERROR")
        metadata = tests.tm.not_none(result.error_data)
        tests.tm.that(metadata[c.Cli.PROCESS_EXIT_CODE_KEY], eq=exit_code)
        tests.tm.that(metadata["operation"], eq=c.Cli.OP_EXECUTE_APPLICATION)
        tests.tm.that(
            metadata["reason"],
            eq=c.Cli.ERR_EXIT_WITH_CODE.format(exit_code=exit_code),
        )
        tests.tm.that(metadata["cause"], eq=metadata["reason"])
        tests.tm.that(result.exception, none=True)
        tests.tm.that(records, eq=[])
        tests.tm.that(service.finalize_result(result), eq=exit_code)
        terminal = [
            record for record in records if record.level == c.LogLevel.CRITICAL.lower()
        ]
        tests.tm.that(len(terminal), eq=1)
        tests.tm.that(terminal[0].message, eq=result.error)
        tests.tm.ok(terminal[0].exception is result.exception)
        tests.tm.that(terminal[0].context["error_code"], eq=result.error_code)
        tests.tm.that(terminal[0].context["error_data"], eq=metadata)

    @staticmethod
    def test_execute_app_prefers_real_failure_message() -> None:
        """Preserve the real framework failure message at the public boundary."""
        app = flext_cli.cli.create_app_with_common_params(
            name="sample",
            help_text="Failure group",
        )
        group = flext_cli.cli.create_group(
            help_text="Grouped failure commands", name="group"
        )

        def fail_handler(_params: p.Tests.SampleInput) -> t.JsonValue:
            flext_cli.cli.exit(code=1)
            return True

        flext_cli.cli.register_command(
            group,
            name="fail",
            help_text="Fail intentionally",
            command=flext_cli.cli.model_command(
                tests.m.Tests.SampleInput, fail_handler
            ),
        )
        flext_cli.cli.add_group(app, name="group", group=group)
        result = flext_cli.cli.execute_app(
            app,
            prog_name="sample",
            args=["group", "fail", "--name", "alice"],
        )

        tests.tm.fail(result)
        tests.tm.that(result.error, has="CLI exited with code 1")

    @staticmethod
    def test_execute_app_preserves_click_usage_errors() -> None:
        """Preserve Click usage details when a command name is invalid."""
        app = flext_cli.cli.create_app_with_common_params(
            name="sample",
            help_text="Failure group",
        )
        group = flext_cli.cli.create_group(
            help_text="Grouped failure commands", name="group"
        )

        flext_cli.cli.register_command(
            group,
            name="ok",
            help_text="Successful command",
            command=lambda: True,
        )
        flext_cli.cli.add_group(app, name="group", group=group)

        result = flext_cli.cli.execute_app(
            app,
            prog_name="sample",
            args=["group", "missing-command"],
        )

        tests.tm.fail(result)
        tests.tm.that(result.error, has="No such command 'missing-command'")


__all__: list[str] = ["TestsFlextCliServiceAppExecution"]
