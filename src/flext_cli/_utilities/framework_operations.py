"""Private Click/Typer adapter behind the public FLEXT CLI facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import gc
import signal
from typing import TYPE_CHECKING

from flext_cli import _utilities, c
from flext_cli._utilities import _runtime

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, MutableMapping, Sequence
    from inspect import Parameter
    from types import FrameType, GenericAlias
    from typing import Never

    from flext_cli import m, p, t


class FlextCliUtilitiesFramework:
    """Run CLI operations through the private runtime adapter on first use."""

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
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_exit_result(result)

    @classmethod
    def framework_create_app(
        cls,
        *,
        name: str | None,
        help_text: str,
        add_completion: bool = True,
    ) -> p.Cli.Application:
        """Create one private Typer application behind the neutral protocol.

        Args:
            name: Application name shown in CLI help; None keeps the default.
            help_text: Application description shown in CLI help.
            add_completion: Whether the CLI exposes shell completion support.

        Returns:
            The created neutral application wrapper.

        """
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_create_app(
            name=name, help_text=help_text, add_completion=add_completion
        )

    @classmethod
    def framework_add_group(
        cls,
        application: p.Cli.Application,
        *,
        name: str,
        group: p.Cli.Application,
    ) -> None:
        """Attach one private application group.

        Args:
            application: Parent application receiving the group.
            name: Group name used to invoke the attached commands.
            group: Child application mounted as the named group.

        """
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_add_group(
            application, name=name, group=group
        )

    @staticmethod
    def framework_command_context_annotation() -> type:
        """Return the annotation under which Typer injects the command context.

        Returns:
            The framework context type a command parameter declares.

        """
        return (
            _utilities.FlextCliUtilitiesRuntimeTyper
        ).framework_command_context_annotation()

    @classmethod
    def framework_supplied_options(
        cls,
        options: MutableMapping[str, t.Cli.CliValue],
        context_parameter: str,
    ) -> dict[str, t.Cli.CliValue]:
        """Pop the injected context and keep only the options the user supplied.

        A value Typer filled from its default stays out, so model validators
        that tell "given" from "default" keep working.

        Returns:
            The supplied options keyed by parameter name.

        """
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_supplied_options(
            options, context_parameter
        )

    @staticmethod
    def framework_option_spelling(parameter: Parameter) -> str | None:
        """Return the option spelling a user types for one command parameter.

        Returns:
            The first declared option name, or ``None`` for a non-option.

        """
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_option_spelling(
            parameter
        )

    @classmethod
    def framework_reject_input(
        cls,
        error: m.ValidationError,
        spellings: Mapping[str, str],
        *,
        hide_input: bool = False,
    ) -> Never:
        """Reject an input model Pydantic refused as a native Click usage error.

        Input validation of CLI arguments is a usage error: Click renders the
        usage line and one message naming the option as the user types it, and
        exits with its own usage code. Like Click itself, the first offending
        parameter is reported, and the scalar value typed is quoted (Click:
        ``'x' is not a valid integer.``) unless the model hides its input in
        errors (``hide_input``).
        """
        _utilities.FlextCliUtilitiesRuntimeTyper.framework_reject_input(
            error, spellings, hide_input=hide_input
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
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_report_usage_error(
            result
        )

    @classmethod
    def framework_register_callback(
        cls,
        application: p.Cli.Application,
        callback: t.Cli.CliCommand,
    ) -> None:
        """Register one application callback.

        Args:
            application: Application owning the callback.
            callback: Callback invoked before command dispatch.

        """
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_register_callback(
            application, callback
        )

    @classmethod
    def framework_register_command(
        cls,
        application: p.Cli.Application,
        *,
        name: str,
        help_text: str,
        command: t.Cli.CliCommand,
    ) -> None:
        """Register one named command.

        Args:
            application: Application owning the command.
            name: Command name used on the command line.
            help_text: Command description shown in CLI help.
            command: Command handler registered under the name.

        """
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_register_command(
            application, name=name, help_text=help_text, command=command
        )

    @classmethod
    def framework_register_route(
        cls,
        application: p.Cli.Application,
        *,
        name: str,
        help_text: str,
        build: t.Cli.NullaryOperation[t.Cli.CliCommand],
    ) -> None:
        """Register one named command whose callable builds when it parses.

        Listing the application, rendering its help, or running another
        command never calls ``build``.

        Args:
            application: Application owning the command.
            name: Command name used on the command line.
            help_text: Command description shown in CLI help.
            build: Zero-argument builder returning the command callable.

        """
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_register_route(
            application, name=name, help_text=help_text, build=build
        )

    @staticmethod
    def framework_build_parameter(
        field_name: str,
        annotation: type | GenericAlias,
        spec: p.Cli.CliOptionSpec,
        *,
        json_annotation: t.Cli.RuntimeAnnotation | None = None,
        metavar: str | None = None,
    ) -> Parameter:
        """Build one inspect parameter with a private Typer option default.

        With ``json_annotation`` the option carries JSON text that Pydantic
        validates into that declared type while Click parses the argument, so
        malformed JSON or a schema mismatch is a usage error with its cause.
        The adapter is built only on parse; rendering help never builds it.
        ``metavar`` is the help type of an option Typer parses as text while
        the request model validates its declared type.

        Returns:
            The built parameter carrying the private option default.

        """
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_build_parameter(
            field_name,
            annotation,
            spec,
            json_annotation=json_annotation,
            metavar=metavar,
        )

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

        """
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_execute(
            application, prog_name=prog_name, args=args
        )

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
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_execute_external(
            command, prog_name=prog_name, args=args
        )

    @classmethod
    def framework_external_command(
        cls,
        application: p.Cli.Application,
    ) -> p.Cli.ExternalCommand:
        """Expose an adapter-owned application through the command protocol.

        Returns:
            The resulting ``p.Cli.ExternalCommand``.

        """
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_external_command(
            application
        )

    @classmethod
    def framework_help_projection(
        cls, application: p.Cli.Application, *, prog_name: str
    ) -> dict[str, str]:
        """Render the registered command tree through the native help handler.

        Returns:
            Help text by command path, including the empty path for the root.

        """
        return _utilities.FlextCliUtilitiesRuntimeTyper.framework_help_projection(
            application, prog_name=prog_name
        )

    @classmethod
    def framework_exit(cls, code: int = c.Cli.EXIT_CODE_SUCCESS) -> Never:
        """Exit through Typer only while an adapter-owned execution is active."""
        _utilities.FlextCliUtilitiesRuntimeTyper.framework_exit(code)

    @classmethod
    def process_main(cls, entry: Callable[[], int]) -> Never:
        """Run one process entry with signal forwarding and finalization.

        Raises:
            SystemExit: With the entry status or the forwarded signal status.

        """

        def stop(signum: int, _frame: FrameType | None) -> Never:
            raise SystemExit(c.Cli.SIGNAL_EXIT_OFFSET + signum)

        for stopped in (
            _runtime.FlextCliUtilitiesRuntimeProcessCleanup
        ).process_forwarded_signals():
            signal.signal(stopped, stop)
        code = entry()
        gc.freeze()
        raise SystemExit(code)


__all__: list[str] = ["FlextCliUtilitiesFramework"]
