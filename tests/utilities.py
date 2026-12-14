"""Test utilities for flext-cli.

Composes ``FlextTestsUtilities + u`` via MRO. Hosts only flext-cli-specific
helpers; everything generic comes from the parent namespaces.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence, Sequence
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from typing import TYPE_CHECKING

from examples import ExamplesFlextCliUtilities
from flext_tests import FlextTestsUtilities

from flext_cli import FlextCliUtilities, cli, r
from tests import TestsFlextCliSettings, m, p, t, tm

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliUtilities(
    FlextTestsUtilities,
    ExamplesFlextCliUtilities,
    FlextCliUtilities,
):
    """Test utilities for flext-cli."""

    @staticmethod
    def atomic_directory_snapshot(
        path: Path,
        *,
        required: bool = False,
    ) -> p.Cli.AtomicDirectoryState:
        """Read one authenticated empty-directory state through the facade.

        Returns:
            The resulting ``m.Cli.AtomicDirectoryState``.

        """
        result = u.Cli.atomic_read_empty_directory_state(path, required=required)
        tm.ok(result)
        return result.value

    class Tests(FlextTestsUtilities.Tests):
        """flext-cli-specific test utilities."""

        @staticmethod
        def assert_document_failure[T](
            result: p.Result[T],
            exception_type: type[Exception],
            *,
            error_code: str,
        ) -> None:
            """Assert a document failure keeps its native cause and traceback."""
            tm.that(tm.fail(result), has=error_code)
            exception = tm.instance(result.exception, exception_type)
            tm.that(exception.__traceback__, none=False)
            with u.Tests.raises(exception_type) as raised:
                _ = result.value
            tm.ok(raised.value is exception)

        @staticmethod
        def create_test_settings() -> p.Result[p.Cli.Settings]:
            """Create test settings via Railway pattern.

            Returns:
                The resulting ``p.Result[p.Cli.Settings]``.

            """
            settings: p.Cli.Settings = TestsFlextCliSettings()
            return r[p.Cli.Settings].ok(settings)

        @staticmethod
        def sample_group_app[M: t.Cli.ModelLike](
            model_cls: t.ModelClass[M],
            *,
            command_name: str,
        ) -> tuple[p.Cli.Application, Sequence[M]]:
            """Mount one capturing model command under the ``sample`` group.

            The application is built through the public facade; every request
            model the command parses is appended to the returned sequence.

            Returns:
                The root application and the live sequence of parsed requests.

            """
            captured: MutableSequence[M] = []
            app = cli.create_app_with_common_params(
                name="root",
                help_text="Root application",
            )
            group = cli.create_group(help_text="Sample group", name="sample")

            def handle(params: M) -> t.JsonValue:
                captured.append(params)
                return True

            cli.register_command(
                group,
                name=command_name,
                help_text=f"Run {command_name} command",
                command=cli.model_command(model_cls, handle),
            )
            cli.add_group(app, name="sample", group=group)
            return app, captured

        @staticmethod
        def invoke_model_command[M: t.Cli.ModelLike, TResult: t.JsonPayload](
            model_cls: t.ModelClass[M],
            handler: p.Cli.ModelCommandHandler[M, TResult],
            args: Sequence[str],
            *,
            settings: t.Cli.ModelLike | None = None,
        ) -> p.Cli.CommandOutput:
            """Register one model command as ``run`` in a real app and invoke it.

            A model command is a Typer command: it is exercised only through the
            public invocation facade, never called as a plain function.

            Returns:
                The invocation result of ``run`` with the given arguments.

            """
            app = cli.create_app_with_common_params(
                name="model-command-app",
                help_text="Model command app",
            )
            cli.register_command(
                app,
                name="run",
                help_text="Run",
                command=cli.model_command(model_cls, handler, settings=settings),
            )
            invocation = u.Tests.invoke_app(app, args=["run", *args])
            tm.ok(invocation)
            return invocation.value

        @staticmethod
        def create_cli_app() -> p.Result[p.Cli.Application]:
            """Create CLI app via Railway pattern.

            Returns:
                The resulting ``p.Result[p.Cli.Application]``.

            """
            return r[p.Cli.Application].ok(
                cli.create_app_with_common_params(
                    name="tests-cli",
                    help_text="Test CLI app",
                ),
            )

        @staticmethod
        def invoke_app(
            app: p.Cli.Application, *, args: Sequence[str]
        ) -> p.Result[p.Cli.CommandOutput]:
            """Invoke the registered application with its native exit handling.

            Returns:
                Captured streams and the process outcome.

            """
            application = tm.instance(app, u.Cli.TyperApplication)
            stdout, stderr = StringIO(), StringIO()
            env = {
                "NO_COLOR": "1",
                "GITHUB_ACTIONS": "",
                "FORCE_COLOR": "",
                "PY_COLORS": "",
            }
            code = 0
            with tm.scope(env=env), redirect_stdout(stdout), redirect_stderr(stderr):
                try:
                    application.backend(args=list(args), prog_name=app.name)
                except SystemExit as exc:
                    code = int(exc.code or 0)
            return r[p.Cli.CommandOutput].ok(
                m.Cli.CommandOutput(
                    stdout=stdout.getvalue(),
                    stderr=stderr.getvalue(),
                    outcome=m.Cli.ProcessOutcome(
                        raw_return_code=code, timed_out=False, forwarded_signal=None
                    ),
                )
            )


u = TestsFlextCliUtilities

__all__: list[str] = ["TestsFlextCliUtilities", "u"]
