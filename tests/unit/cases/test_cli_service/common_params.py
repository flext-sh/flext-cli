"""Real Typer integration tests for the public flext-cli CLI facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_cli import cli
from tests import FlextCli, c, m, p, tm, u

if TYPE_CHECKING:
    from collections.abc import Sequence


class TestsFlextCliServiceCommonParams:
    """Covers model commands and common parameters applied to settings."""

    @staticmethod
    def test_model_command_updates_runtime_settings_fields() -> None:
        """Apply model command values to the validated runtime settings model."""

        class RuntimeSettings(m.BaseModel):
            debug: bool = False

        settings = RuntimeSettings()
        received: list[p.Cli.CliParamsConfig] = []

        def handle(params: p.Cli.CliParamsConfig) -> bool:
            received.append(params)
            return params.debug is True

        app = cli.create_app_with_common_params(
            name="runtime-settings",
            help_text="Runtime settings application",
        )
        cli.register_command(
            app,
            name="run",
            help_text="Run",
            command=cli.model_command(
                m.Cli.CliParamsConfig,
                handle,
                settings=settings,
            ),
        )
        result = u.Tests.invoke_app(app, args=["run", "--debug"])

        tm.ok(result)
        tm.ok(u.Cli.process_succeeded(result.value.outcome))
        tm.that(len(received), eq=1)
        tm.that(received[0].debug, eq=True)

    @staticmethod
    def _invoke_common_app(args: Sequence[str]) -> p.Result[p.Cli.CommandOutput]:
        """Register one inspect command and invoke the shared application.

        Returns:
            The resulting ``p.Result[p.Cli.CommandOutput]``.

        """
        service = FlextCli.with_settings(cli.settings.clone())
        app = service.create_app_with_common_params(
            name="sample",
            help_text="Sample application",
        )
        service.register_command(
            app,
            name="inspect",
            help_text="Inspect settings",
            command=lambda: True,
        )
        return u.Tests.invoke_app(app, args=args)

    @staticmethod
    def test_create_app_with_common_params_applies_settings() -> None:
        """Apply the shared debug option through the public invocation facade."""
        result = TestsFlextCliServiceCommonParams._invoke_common_app([
            "--debug",
            "inspect",
        ])

        tm.ok(result)
        tm.ok(u.Cli.process_succeeded(result.value.outcome))

    @staticmethod
    def test_create_app_with_common_params_applies_log_level() -> None:
        """Apply the shared log-level option through the public invocation facade."""
        result = TestsFlextCliServiceCommonParams._invoke_common_app(
            ["--log-level", c.LogLevel.DEBUG, "inspect"],
        )

        tm.ok(result)
        tm.ok(u.Cli.process_succeeded(result.value.outcome))

    @staticmethod
    def test_model_command_generates_real_typer_options() -> None:
        """Generate and execute real options from a canonical request model."""
        app, captured = u.Tests.sample_group_app(
            m.Tests.SampleInput, command_name="run"
        )
        help_result = u.Tests.invoke_app(app, args=["sample", "run", "--help"])
        exec_result = u.Tests.invoke_app(
            app,
            args=[
                "sample",
                "run",
                "--name",
                "alice",
                "--count",
                "3",
                "--dry-run",
                "--output-format",
                c.Cli.OutputFormats.JSON,
            ],
        )

        tm.ok(help_result)
        tm.ok(exec_result)
        tm.ok(u.Cli.process_succeeded(help_result.value.outcome))
        tm.that(help_result.value.stdout, has="Target name")
        tm.that(help_result.value.stdout, has="Dry-run mode")
        tm.ok(u.Cli.process_succeeded(exec_result.value.outcome))
        tm.that(len(captured), eq=1)
        tm.that(captured[0].name, eq="alice")
        tm.that(captured[0].count, eq=3)
        tm.ok(captured[0].dry_run)
        tm.that(captured[0].output_format, eq=c.Cli.OutputFormats.JSON)


__all__: list[str] = ["TestsFlextCliServiceCommonParams"]
