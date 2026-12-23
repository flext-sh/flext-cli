"""Real Typer integration tests for the public flext-cli CLI facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_infra import FlextInfraTestRunner

from flext_cli import cli
from tests import FlextCli, c, m, p, settings, tm

# NOTE (multi-agent, mro-wkii.19.4): app creation owns the settings singleton.

if TYPE_CHECKING:
    from tests import t


class TestsFlextCliServiceAppExecution:
    """Covers application exit codes and failure messages."""

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.usefixtures("preserve_logging")
    def test_execute_app_handles_nonzero_int_result() -> None:
        """Convert a nonzero integer command result into a failed Result."""
        app = cli.create_app_with_common_params(name="int-app", help_text="Int app")
        cli.register_command(
            app,
            name="return-two",
            help_text="Return int",
            command=lambda: 2,
        )

        result = cli.execute_app(app, prog_name="int-app", args=["return-two"])

        tm.fail(result)
        tm.that(result.error, has="CLI exited with code 2")
        tm.that(
            tm.not_none(result.error_data)[c.Cli.PROCESS_EXIT_CODE_KEY],
            eq=2,
        )
        tm.that(cli.finalize_result(result), eq=2)

    @staticmethod
    def test_execute_app_handles_typer_exit_zero_branch() -> None:
        """Normalize a real zero Typer exit into successful execution."""
        app = cli.create_app_with_common_params(name="zero-app", help_text="Zero app")
        cli.register_command(
            app,
            name="exit-zero",
            help_text="Exit zero",
            command=lambda: cli.exit(code=0),
        )

        result = cli.execute_app(app, prog_name="zero-app", args=["exit-zero"])

        tm.ok(result)

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.usefixtures("preserve_logging")
    @FlextInfraTestRunner.nodes.mark.parametrize("exit_code", [1, 17])
    def test_execute_app_handles_typer_exit_nonzero_branch_real(exit_code: int) -> None:
        """Keep native status and metadata quiet until one terminal FATAL."""
        records: list[p.LoggingRecord] = []
        service = FlextCli(
            runtime_settings=settings.clone(
                log_level=c.LogLevel.INFO,
                debug=False,
                trace=False,
                async_logging=False,
            ),
            structlog_options=m.StructlogOptions(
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

        tm.fail(result)
        tm.that(
            result.error,
            has=c.Cli.ERR_EXIT_WITH_CODE.format(exit_code=exit_code),
        )
        tm.that(result.error_code, eq="OPERATION_ERROR")
        metadata = tm.not_none(result.error_data)
        tm.that(metadata[c.Cli.PROCESS_EXIT_CODE_KEY], eq=exit_code)
        tm.that(metadata["operation"], eq=c.Cli.OP_EXECUTE_APPLICATION)
        tm.that(
            metadata["reason"],
            eq=c.Cli.ERR_EXIT_WITH_CODE.format(exit_code=exit_code),
        )
        tm.that(metadata["cause"], eq=metadata["reason"])
        tm.that(result.exception, none=True)
        tm.that(records, eq=[])
        tm.that(service.finalize_result(result), eq=exit_code)
        terminal = [
            record for record in records if record.level == c.LogLevel.CRITICAL.lower()
        ]
        tm.that(len(terminal), eq=1)
        tm.that(terminal[0].message, eq=result.error)
        tm.ok(terminal[0].exception is result.exception)
        tm.that(terminal[0].context["error_code"], eq=result.error_code)
        tm.that(terminal[0].context["error_data"], eq=metadata)

    @staticmethod
    def test_execute_app_prefers_real_failure_message() -> None:
        """Preserve the real framework failure message at the public boundary."""
        app = cli.create_app_with_common_params(
            name="sample",
            help_text="Failure group",
        )
        group = cli.create_group(help_text="Grouped failure commands", name="group")

        def fail_handler(_params: p.Tests.SampleInput) -> t.JsonValue:
            cli.exit(code=1)
            return True

        cli.register_command(
            group,
            name="fail",
            help_text="Fail intentionally",
            command=cli.model_command(m.Tests.SampleInput, fail_handler),
        )
        cli.add_group(app, name="group", group=group)
        result = cli.execute_app(
            app,
            prog_name="sample",
            args=["group", "fail", "--name", "alice"],
        )

        tm.fail(result)
        tm.that(result.error, has="CLI exited with code 1")

    @staticmethod
    def test_execute_app_preserves_click_usage_errors() -> None:
        """Preserve Click usage details when a command name is invalid."""
        app = cli.create_app_with_common_params(
            name="sample",
            help_text="Failure group",
        )
        group = cli.create_group(help_text="Grouped failure commands", name="group")

        cli.register_command(
            group,
            name="ok",
            help_text="Successful command",
            command=lambda: True,
        )
        cli.add_group(app, name="group", group=group)

        result = cli.execute_app(
            app,
            prog_name="sample",
            args=["group", "missing-command"],
        )

        tm.fail(result)
        tm.that(result.error, has="No such command 'missing-command'")


__all__: list[str] = ["TestsFlextCliServiceAppExecution"]
