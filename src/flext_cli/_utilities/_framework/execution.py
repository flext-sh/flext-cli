"""Execution of applications with every framework exit normalized.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from contextvars import ContextVar
from typing import TYPE_CHECKING

import click
import typer

from flext_cli import c, e, p, r, t
from flext_cli._utilities._framework import FlextCliUtilitiesFrameworkApplication

if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import ClassVar, Never


class FlextCliUtilitiesFrameworkExecution:
    """Run applications and end the process through one boundary."""

    _active_execution: ClassVar[ContextVar[bool]] = ContextVar(
        "flext_cli_active_execution",
        default=False,
    )

    _active_failure: ClassVar[ContextVar[p.Result[t.Cli.ResultValue] | None]] = (
        ContextVar("flext_cli_active_failure", default=None)
    )

    @classmethod
    def framework_exit_result[TResult](
        cls,
        result: p.Result[TResult],
    ) -> bool:
        """Capture a failed Result and exit, or report a direct invocation.

        Inside an adapter-owned execution the failure is captured for
        ``framework_execute`` to return.

        Returns:
            The resulting ``bool``.

        """
        if not cls._active_execution.get():
            return False

        cls._active_failure.set(r[t.Cli.ResultValue].from_failure(result))
        return cls.framework_exit(code=c.Cli.EXIT_CODE_FAILURE)

    @staticmethod
    def _exit_code_result(exit_result: t.JsonPayload) -> p.Result[bool]:
        """Normalize one framework return value through the exception facade.

        Only a non-boolean integer other than success is an exit failure.
        Its status accompanies the native operation-error metadata.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        exit_code = (
            exit_result
            if isinstance(exit_result, int) and not isinstance(exit_result, bool)
            else c.Cli.EXIT_CODE_SUCCESS
        )
        if exit_code == c.Cli.EXIT_CODE_SUCCESS:
            return r[bool].ok(value=True)
        failure = e.fail_operation(
            c.Cli.OP_EXECUTE_APPLICATION,
            c.Cli.ERR_EXIT_WITH_CODE.format(exit_code=exit_code),
            result_type=r[bool],
        )
        return r.fail(
            r.require_error(failure),
            error_code=failure.error_code,
            error_data={
                **(failure.error_data if failure.error_data is not None else {}),
                c.Cli.PROCESS_EXIT_CODE_KEY: exit_code,
            },
            exception=failure.exception,
        )

    @staticmethod
    def framework_report_usage_error[TResult](result: p.Result[TResult]) -> int | None:
        """Render a Click usage failure natively and return its exit code.

        Click's own ``show`` prints the usage line and the message with the
        option spelling, without a traceback; its ``exit_code`` is the usage
        code. Only a failure whose own exit code is ``c.Cli.EXIT_CODE_USAGE``
        is a usage error; any other Click exception (for example a plain
        ``ClickException`` or ``FileError``, exit code 1) is a real failure and
        returns ``None`` so the caller logs it.

        Returns:
            Click's exit code when the failure is a usage error, else ``None``.

        """
        exception = result.exception
        if (
            isinstance(exception, p.Cli.UsageFailure)
            and exception.exit_code == c.Cli.EXIT_CODE_USAGE
        ):
            exception.show()
            return exception.exit_code
        return None

    @classmethod
    def framework_execute(
        cls,
        application: p.Cli.Application,
        *,
        prog_name: str,
        args: Sequence[str] | None = None,
    ) -> p.Result[bool]:
        """Execute one application and normalize every framework exit path.

        Returns:
            The resulting ``p.Result[bool]``.

        Raises:
            SystemExit: If a ``SystemExit`` is caught.
            Abort: If a ``typer.Abort`` is caught.
            Exit: If a ``typer.Exit`` is caught.

        """
        cli_args = list(args) if args is not None else sys.argv[1:]
        private_application = FlextCliUtilitiesFrameworkApplication.unwrap(application)
        command = typer.main.get_command(private_application.backend)
        original_argv = sys.argv.copy()
        token = cls._active_execution.set(True)
        failure_token = cls._active_failure.set(None)
        captured_failure: p.Result[t.Cli.ResultValue] | None = None
        try:
            sys.argv = [prog_name, *cli_args]
            exit_result = command.main(
                args=cli_args,
                prog_name=prog_name,
                standalone_mode=False,
            )
        # typer vendors its own click, so a usage error raised while resolving a
        # command is typer._click.exceptions.UsageError -- a DIFFERENT class from
        # the click.ClickException imported here. Catching only the latter let an
        # unknown command escape every handler and propagate out of the facade.
        except (click.ClickException, typer.TyperException) as exc:
            return e.fail_validation(error=exc, result_type=r[bool])
        except typer.Abort:
            raise
        except (typer.Exit, SystemExit) as exc:
            if (failure := cls._active_failure.get()) is not None:
                return r[bool].from_failure(failure)
            if isinstance(exc, typer.Exit) and exc.exit_code == c.Cli.EXIT_CODE_SUCCESS:
                return r[bool].ok(value=True)
            raise
        finally:
            sys.argv = original_argv
            captured_failure = cls._active_failure.get()
            cls._active_failure.reset(failure_token)
            cls._active_execution.reset(token)
        if captured_failure is not None:
            return r[bool].from_failure(captured_failure)
        return cls._exit_code_result(exit_result)

    @classmethod
    def framework_execute_external(
        cls,
        command: p.Cli.ExternalCommand,
        *,
        prog_name: str,
        args: Sequence[str] | None = None,
    ) -> p.Result[bool]:
        """Execute a foreign Click-compatible command inside the boundary.

        ``SystemExit`` and ``click.Abort`` raised by the command propagate.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        try:
            # mro-wkii.17 (codex): normalize the public immutable sequence once
            # at the private Click boundary instead of weakening its protocol.
            exit_result = command.main(
                args=list(args) if args is not None else None,
                prog_name=prog_name,
                standalone_mode=False,
            )
        except click.ClickException as exc:
            return e.fail_validation(error=exc, result_type=r[bool])
        return cls._exit_code_result(exit_result)

    @classmethod
    def framework_exit(cls, code: int = c.Cli.EXIT_CODE_SUCCESS) -> Never:
        """Exit through Typer only while an adapter-owned execution is active.

        Raises:
            SystemExit: Always.
            Exit: If ``cls._active_execution.get()``.

        """
        if cls._active_execution.get():
            raise typer.Exit(code=code)
        raise SystemExit(code)


__all__: list[str] = ["FlextCliUtilitiesFrameworkExecution"]
