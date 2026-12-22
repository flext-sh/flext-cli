"""Real Typer integration tests for the public flext-cli CLI facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Annotated

import flext_infra

import flext_cli
import tests
from tests import m


class TestsFlextCliServiceParamFlags:
    """Covers excluded fields and common flag combinations."""

    @staticmethod
    def test_model_command_skips_excluded_fields() -> None:
        """Exclude model fields marked private from the generated CLI surface."""

        class ExcludedFieldModel(m.BaseModel):
            visible: Annotated[
                str, m.Field(..., description="Visible", validate_default=True)
            ]
            hidden: str = m.Field("secret", exclude=True, validate_default=True)

        app = flext_cli.cli.create_app_with_common_params(
            name="exclude-app",
            help_text="Exclude app",
        )
        flext_cli.cli.register_command(
            app,
            name="run",
            help_text="Run",
            command=flext_cli.cli.model_command(
                ExcludedFieldModel, lambda _params: True
            ),
        )
        help_result = tests.u.Tests.invoke_app(app, args=["run", "--help"])

        tests.tm.ok(help_result)
        tests.tm.ok(tests.u.Cli.process_succeeded(help_result.value.outcome))
        tests.tm.that(help_result.value.stdout, has="--visible")
        tests.tm.fail("--hidden" in help_result.value.stdout)

    @staticmethod
    def test_create_app_with_common_params_accepts_trace_without_debug() -> None:
        """Trace adds diagnostic detail without requiring debug mode."""
        service = flext_cli.FlextCli.with_settings(
            flext_cli.cli.settings.clone(debug=False)
        )
        app = service.create_app_with_common_params(
            name="trace-app", help_text="Trace app"
        )
        service.register_command(app, name="ok", help_text="OK", command=lambda: True)

        invoke_result = tests.u.Tests.invoke_app(app, args=["--trace", "ok"])

        tests.tm.ok(invoke_result)
        tests.tm.ok(tests.u.Cli.process_succeeded(invoke_result.value.outcome))
        tests.tm.ok(service.settings.trace)
        tests.tm.fail(service.settings.debug)

    @staticmethod
    def test_create_app_with_common_params_no_flags_keeps_settings() -> None:
        """Preserve settings when the invocation supplies no shared flags."""
        app = flext_cli.cli.create_app_with_common_params(
            name="identity-app",
            help_text="Identity app",
        )
        flext_cli.cli.register_command(
            app, name="ok", help_text="OK", command=lambda: True
        )
        shared_flags = ("debug", "trace", "cli_verbose", "cli_quiet", "log_level")
        flags_before = {
            name: value
            for name, value in flext_cli.cli.settings.model_dump().items()
            if name in shared_flags
        }

        invoke_result = tests.u.Tests.invoke_app(app, args=["ok"])

        tests.tm.ok(invoke_result)
        tests.tm.ok(tests.u.Cli.process_succeeded(invoke_result.value.outcome))
        tests.tm.that(
            {
                name: value
                for name, value in flext_cli.cli.settings.model_dump().items()
                if name in shared_flags
            },
            eq=flags_before,
        )

    @staticmethod
    def test_execute_app_propagates_unexpected_exception() -> None:
        """Propagate unexpected command defects with their original cause."""
        app = flext_cli.cli.create_app_with_common_params(
            name="error-app", help_text="Error app"
        )
        flext_cli.cli.register_command(
            app,
            name="boom",
            help_text="Boom command",
            command=lambda: (_ for _ in ()).throw(ValueError("boom")),
        )

        with flext_infra.FlextInfraTestRunner.nodes.raises(ValueError, match="boom"):
            flext_cli.cli.execute_app(app, prog_name="error-app", args=["boom"])


__all__: list[str] = ["TestsFlextCliServiceParamFlags"]
