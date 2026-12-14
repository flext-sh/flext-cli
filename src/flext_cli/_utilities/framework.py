"""Private Click/Typer adapter behind the public FLEXT CLI facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import gc
import signal
import sys
from collections.abc import Callable, Mapping, MutableMapping, Sequence
from contextlib import redirect_stdout
from contextvars import ContextVar
from inspect import Parameter
from io import StringIO
from types import EllipsisType, FrameType, GenericAlias
from typing import ClassVar, Never, override

import click
import typer
from flext_core import e, r, u
from typer.core import TyperCommand, TyperGroup
from typer.models import OptionInfo
from typer.testing import CliRunner

from flext_cli import _utilities, c, m, p, t
from flext_cli._utilities import _runtime


class FlextCliUtilitiesFramework:
    """Single adapter owning all Click/Typer runtime interaction."""

    # Typer injects its vendored click context, the base of typer.Context, so an
    # isinstance check against typer.Context rejects every injected context. The
    # issubclass filter proves at import time that this exact class satisfies the
    # structural contract the supplied-options filter reads.
    _TYPER_CLICK_CONTEXT: ClassVar[type[p.Cli.CommandContext]] = next(
        base
        for base in typer.Context.__mro__[1:]
        if base.__name__ == "Context" and issubclass(base, p.Cli.CommandContext)
    )

    class TyperApplication:
        """Private application implementation hidden behind ``p.Cli.Application``."""

        __slots__ = ("_app", "_name")

        def __init__(self, app: typer.Typer, *, name: str | None) -> None:
            self._app = app
            self._name = name

        @property
        def name(self) -> str | None:
            """The configured application name."""
            return self._name

        @property
        def backend(self) -> typer.Typer:
            """The backend object inside this private adapter module."""
            return self._app

        def callback(
            self,
        ) -> Callable[[Callable[..., t.JsonPayload]], Callable[..., t.JsonPayload]]:
            """Return the private framework callback decorator.

            Returns:
                The private framework callback decorator.

            """
            return self._app.callback()

        def command[TCommand: Callable[..., t.JsonPayload]](
            self,
            name: str | None = None,
            *,
            help_text: str | None = None,
        ) -> Callable[[TCommand], TCommand]:
            """Return a typed command decorator through the neutral contract.

            Returns:
                A typed command decorator through the neutral contract.

            """
            return self._app.command(name, help=help_text)

        def add_typer(self, group: p.Cli.Application, *, name: str) -> None:
            """Attach another adapter-owned application as a child group.

            Raises:
                TypeError: If CLI group was not created by flext_cli.

            """
            if not isinstance(group, FlextCliUtilitiesFramework.TyperApplication):
                msg = "CLI group was not created by flext_cli"
                raise TypeError(msg)
            self._app.add_typer(group.backend, name=name)

    class ClickCommand:
        """Private command implementation satisfying ``p.Cli.ExternalCommand``."""

        __slots__ = ("_command",)

        def __init__(self, command: p.Cli.ExternalCommand) -> None:
            self._command = command

        def main(
            self,
            args: list[str] | None = None,
            prog_name: str | None = None,
            *,
            standalone_mode: bool = True,
        ) -> t.JsonPayload:
            """Execute and validate the backend command result at the boundary.

            Returns:
                The resulting ``t.JsonPayload``.

            """
            result = self._command.main(
                args=args,
                prog_name=prog_name,
                standalone_mode=standalone_mode,
            )
            return (
                _utilities.FlextCliUtilitiesConversion
            ).JSON_VALUE_ADAPTER.validate_python(result)

    class TypedContextCommand(TyperCommand):
        """Typer command whose contexts are Typer's public ``typer.Context``.

        ``typer.Context`` adds no behavior to the context Typer's commands
        otherwise create; it lets a route return its context through the
        public type.
        """

        context_class = typer.Context

    class RouteCommand(TyperCommand):
        """Command listed by name and help whose options build when it parses.

        Its registered callback takes no parameters, so Typer converts it at no
        cost; calling that callback returns the real command callable, which
        Typer converts only when this command parses its own arguments.
        """

        @override
        def make_context(
            self,
            info_name: str | None,
            args: list[str],
            parent: typer.Context | None = None,
            **extra: t.Cli.CliValue,
        ) -> typer.Context:
            """Build the real command and parse the arguments with it.

            Returns:
                The context of the real command; its own invoke and help apply.

            Raises:
                TypeError: If the route registered without a builder or its
                    command created a context of another class.

            """
            if self.callback is None:
                msg = f"Route {self.name!r} registered without a builder"
                raise TypeError(msg)
            route = typer.Typer(add_completion=False)
            _ = route.command(
                self.name,
                help=self.help,
                context_settings=dict(self.context_settings),
                cls=FlextCliUtilitiesFramework.TypedContextCommand,
            )(self.callback())
            command = typer.main.get_command(route)
            # Typer appends application-level parameters (shell completion) to a
            # single-command application's command; they belong to the route.
            command.params.extend(self.params)
            context = command.make_context(info_name, args, parent=parent, **extra)
            if not isinstance(context, typer.Context):
                msg = (
                    f"Route {self.name!r} created a {type(context).__name__} context, "
                    "not the Typer invocation context"
                )
                raise TypeError(msg)
            return context

        @override
        def invoke(self, ctx: typer.Context) -> t.JsonPayload:
            """Run the real command whose context ``make_context`` returned.

            A group invokes its subcommand through that context, but a
            single-command application invokes the command it parsed with, so
            this stand-in forwards to the real command.

            Returns:
                The real command's result.

            Raises:
                TypeError: If the context was not built by a real command.

            """
            command = ctx.command
            if command is self:
                msg = f"Route {self.name!r} invoked without its built command"
                raise TypeError(msg)
            return command.invoke(ctx)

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
    def _unwrap(
        application: p.Cli.Application,
    ) -> FlextCliUtilitiesFramework.TyperApplication:
        """Return the private application or fail on a foreign implementation.

        Returns:
            The private application or fail on a foreign implementation.

        Raises:
            TypeError: If CLI application was not created by flext_cli.

        """
        if not isinstance(application, FlextCliUtilitiesFramework.TyperApplication):
            msg = "CLI application was not created by flext_cli"
            raise TypeError(msg)
        return application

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
        return FlextCliUtilitiesFramework.TyperApplication(
            typer.Typer(name=name, help=help_text, add_completion=add_completion),
            name=name,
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
        cls._unwrap(application).add_typer(group, name=name)

    @staticmethod
    def framework_command_context_annotation() -> type:
        """Return the annotation under which Typer injects the command context.

        Returns:
            The framework context type a command parameter declares.

        """
        return typer.Context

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

        Raises:
            TypeError: Typer did not inject the command context.

        """
        context = options.pop(context_parameter)
        if not isinstance(context, cls._TYPER_CLICK_CONTEXT):
            msg = "Typer did not inject the command context"
            raise TypeError(msg)
        return {
            key: value
            for key, value in options.items()
            if (source := context.get_parameter_source(key)) is not None
            and source.name != c.Cli.PARAMETER_SOURCE_DEFAULT
        }

    @staticmethod
    def framework_option_spelling(parameter: Parameter) -> str | None:
        """Return the option spelling a user types for one command parameter.

        Returns:
            The first declared option name, or ``None`` for a non-option.

        """
        declared = parameter.default
        if isinstance(declared, OptionInfo) and declared.param_decls:
            return declared.param_decls[0].split("/")[0]
        return None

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

        Raises:
            BadParameter: Always.

        """
        first = error.errors()[0]
        field = str(first["loc"][0]) if first["loc"] else ""
        hint = spellings.get(field)
        raise typer.BadParameter(
            "; ".join(
                f"{detail['input']!r}: {detail['msg']}"
                if not hide_input and isinstance(detail.get("input"), (str, int, float))
                else detail["msg"]
                for detail in error.errors()
                if detail["loc"] and str(detail["loc"][0]) == field
            )
            or first["msg"],
            param_hint=f"'{hint}'" if hint else None,
        ) from error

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
        _ = cls._unwrap(application).callback()(callback)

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
        _ = cls._unwrap(application).command(name, help_text=help_text)(command)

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
        _ = cls._unwrap(application).backend.command(
            name,
            help=help_text,
            cls=FlextCliUtilitiesFramework.RouteCommand,
        )(build)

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
        option_default: t.Cli.CliValue | EllipsisType | None = (
            ... if spec.required else spec.default
        )

        option = OptionInfo(
            default=option_default,
            param_decls=list(spec.declarations),
            help=spec.help_text or None,
            parser=(
                None
                if json_annotation is None
                else FlextCliUtilitiesFramework._json_parser(json_annotation)
            ),
            metavar=metavar
            if json_annotation is None
            else c.Cli.CLI_JSON_OPTION_METAVAR,
        )
        return Parameter(
            field_name,
            kind=Parameter.KEYWORD_ONLY,
            default=option,
            annotation=annotation,
        )

    @staticmethod
    def _json_parser(
        annotation: t.Cli.RuntimeAnnotation,
    ) -> Callable[[str], t.JsonPayload]:
        """Build the parse hook validating one JSON option into its declared type.

        The adapter is built only on parse; rendering help never builds it.

        Returns:
            The resulting parse hook carrying the declared annotation.

        """

        def parse(raw: str) -> t.JsonPayload:
            adapter: t.ValueAdapter[t.JsonPayload] = u.type_adapter(annotation)
            try:
                return adapter.validate_json(raw)
            except ValueError as exc:
                # Click's parser hook discards a ValueError's text; the usage
                # error carries the Pydantic cause and chains the original.
                raise typer.BadParameter(str(exc)) from exc

        return parse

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
        private_application = cls._unwrap(application)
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
    def framework_external_command(
        cls,
        application: p.Cli.Application,
    ) -> p.Cli.ExternalCommand:
        """Expose an adapter-owned application through the command protocol.

        Returns:
            The resulting ``p.Cli.ExternalCommand``.

        """
        return FlextCliUtilitiesFramework.ClickCommand(
            typer.main.get_command(cls._unwrap(application).backend),
        )

    @classmethod
    def framework_help_projection(
        cls, application: p.Cli.Application, *, prog_name: str
    ) -> dict[str, str]:
        """Render the registered command tree through the native help handler.

        Returns:
            Help text by command path, including the empty path for the root.

        """
        root = typer.main.get_command(cls._unwrap(application).backend)
        paths: list[tuple[str, ...]] = [()]
        groups: list[tuple[tuple[str, ...], TyperGroup]] = []
        if isinstance(root, TyperGroup):
            groups.append(((), root))
        while groups:
            prefix, group = groups.pop()
            for name, command in group.commands.items():
                path = (*prefix, name)
                paths.append(path)
                if isinstance(command, TyperGroup):
                    groups.append((path, command))
        documents: dict[str, str] = {}
        for path in paths:
            with redirect_stdout(StringIO()) as output:
                cls.framework_execute(
                    application, prog_name=prog_name, args=[*path, "--help"]
                ).unwrap()
            documents[" ".join((*path, "--help"))] = output.getvalue()
        return documents

    @classmethod
    def framework_invoke(
        cls,
        application: p.Cli.Application,
        *,
        args: Sequence[str] | None = None,
        charset: str = c.DEFAULT_ENCODING,
        env: Mapping[str, str] | None = None,
    ) -> p.Cli.InvocationResult:
        """Invoke one application through the real framework test runner.

        Captured output renders unstyled so text assertions stay
        presentation-free and stable in styled environments: the runner sets
        ``NO_COLOR`` and neutralizes the terminal-forcing signals typer
        consults instead of it (``GITHUB_ACTIONS``, ``FORCE_COLOR``,
        ``PY_COLORS``); an explicit caller ``env`` entry still wins.

        Returns:
            The resulting ``m.Cli.InvocationResult``.

        """
        runner_env: MutableMapping[str, str | None] = {
            "NO_COLOR": c.ParserBooleanToken.ONE,
            "GITHUB_ACTIONS": "",
            "FORCE_COLOR": "",
            "PY_COLORS": "",
        }
        if env is not None:
            runner_env.update(env)
        runner = CliRunner(charset=charset, env=runner_env)
        private_application = cls._unwrap(application)
        result = runner.invoke(
            private_application.backend,
            args=list(args) if args is not None else None,
        )
        # The runner turns any exception into exit code 1 with no output; an
        # exception that is not the process's own exit escapes unchanged.
        if result.exception is not None and not isinstance(
            result.exception, SystemExit
        ):
            raise result.exception
        return m.Cli.InvocationResult(
            exit_code=result.exit_code,
            stdout=result.stdout,
            stderr=result.stderr,
            outcome=m.Cli.ProcessOutcome(
                raw_return_code=result.exit_code,
                timed_out=False,
                forwarded_signal=None,
            ),
        )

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

    @classmethod
    def process_main(cls, entry: Callable[[], int]) -> Never:
        """Run one CLI entry as the whole process and exit with its code.

        The single process-only owner: in-process callers (tests, embedding
        applications) call the entry itself, never this. An operator signal
        (the supervisor's forwarded set: ``SIGINT``, ``SIGTERM``, ``SIGHUP``)
        raises ``SystemExit(128 + signal)``, so every
        context manager and ``finally`` of the entry runs and its temporary
        files are removed; Python's default handlers would end the process
        without them. After the entry returns, its heap moves to the permanent
        generation, which interpreter finalization does not traverse;
        ``framework_exit`` then ends the process with the entry's exit code.
        """

        def stop(signum: int, _frame: FrameType | None) -> Never:
            raise SystemExit(c.Cli.SIGNAL_EXIT_OFFSET + signum)

        for stopped in (
            _runtime.FlextCliUtilitiesRuntimeProcessCleanup
        ).process_forwarded_signals():
            signal.signal(stopped, stop)
        code = entry()
        gc.freeze()
        cls.framework_exit(code)


__all__: list[str] = ["FlextCliUtilitiesFramework"]
