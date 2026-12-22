"""Real Typer integration tests for the public flext-cli CLI facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import flext_cli
import tests
from tests import m, t

if TYPE_CHECKING:
    from tests import p


class TestsFlextCliServiceModelOptions:
    """Covers list options, handler values and custom declarations."""

    @staticmethod
    def test_model_command_accepts_repeatable_list_options() -> None:
        """Accept repeated model-derived options through the public invocation.

        facade.
        """
        app, captured = tests.u.Tests.sample_group_app(
            m.Tests.RepeatableInput,
            command_name="repeat",
        )
        exec_result = tests.u.Tests.invoke_app(
            app,
            args=[
                "sample",
                "repeat",
                "--make-arg",
                "FILES=a b c.py",
                "--make-arg",
                "VERBOSE=1",
            ],
        )

        tests.tm.ok(exec_result)
        tests.tm.ok(tests.u.Cli.process_succeeded(exec_result.value.outcome))
        tests.tm.that(len(captured), eq=1)
        tests.tm.that(captured[0].make_arg, eq=["FILES=a b c.py", "VERBOSE=1"])

    @staticmethod
    def test_model_command_returns_handler_value() -> None:
        """Return the observable value produced by a model command handler."""
        returned: list[t.JsonValue] = []

        def handle(params: p.Tests.SampleInput) -> t.JsonValue:
            value: t.JsonValue = {
                "name": params.name,
                tests.c.Aggregation.COUNT: params.count,
                "dry_run": params.dry_run,
                "output_format": params.output_format,
            }
            returned.append(value)
            return value

        app = flext_cli.cli.create_app_with_common_params(
            name="handler-app",
            help_text="Handler app",
        )
        flext_cli.cli.register_command(
            app,
            name="run",
            help_text="Run",
            command=flext_cli.cli.model_command(m.Tests.SampleInput, handle),
        )
        invocation = tests.u.Tests.invoke_app(
            app,
            args=[
                "run",
                "--name",
                "alice",
                "--count",
                "3",
                "--dry-run",
                "--output-format",
                tests.c.Cli.OutputFormats.JSON,
            ],
        )

        expected: t.JsonMapping = {
            "name": "alice",
            tests.c.Aggregation.COUNT: 3,
            "dry_run": True,
            "output_format": tests.c.Cli.OutputFormats.JSON,
        }
        tests.tm.ok(invocation)
        tests.tm.ok(tests.u.Cli.process_succeeded(invocation.value.outcome))
        tests.tm.that(returned, eq=[expected])

    @staticmethod
    def test_model_command_uses_custom_param_decls_from_field_extra() -> None:
        """Expose custom option declarations from validated field metadata."""

        class CustomDeclModel(m.BaseModel):
            flag: bool = m.Field(
                default=False,
                validate_default=True,
                description="Custom flag",
                json_schema_extra={"typer_param_decls": ["-f", "--flaggy"]},
            )

        app = flext_cli.cli.create_app_with_common_params(
            name="decl-app", help_text="Decl app"
        )
        flext_cli.cli.register_command(
            app,
            name="run",
            help_text="Run",
            command=flext_cli.cli.model_command(CustomDeclModel, lambda _params: True),
        )
        help_result = tests.u.Tests.invoke_app(app, args=["run", "--help"])

        tests.tm.ok(help_result)
        tests.tm.ok(tests.u.Cli.process_succeeded(help_result.value.outcome))
        tests.tm.that(help_result.value.stdout, has="--flaggy")


__all__: list[str] = ["TestsFlextCliServiceModelOptions"]
