"""FLEXT CLI - Unified Typer abstraction service.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from inspect import cleandoc
from typing import TYPE_CHECKING

from flext_cli import c, m, r, t, u
from flext_cli.services._cli import FlextCliCliAppExecution

if TYPE_CHECKING:
    from collections.abc import Sequence

    from flext_cli import p


class FlextCliCliResultRoutes(FlextCliCliAppExecution):
    """Registers and runs result routes."""

    @staticmethod
    def result_route[M: t.Cli.ModelLike, TResult](
        *,
        metadata: p.Cli.CommandMetadata,
        model_cls: t.ModelClass[M],
        handler: p.Cli.ResultCommandHandler[M, TResult],
        success_formatter: t.Cli.SuccessMessageFormatter[TResult],
        success_type: c.Cli.MessageTypes = c.Cli.MessageTypes.SUCCESS,
    ) -> p.Cli.ResultCommandRoute:
        """Bind a typed operation to the existing heterogeneous CLI contract.

        The framework already validated the request. Its original instance and
        the operation's typed result reach the handler and formatter unchanged.
        Only the formatted text crosses the heterogeneous transport boundary.
        Metadata supplies only command identity and help; output fields stay flat.

        Returns:
            A result route retaining the typed handler and output formatter.

        """
        name = metadata.name

        def execute(params: t.Cli.ModelLike) -> p.Result[str]:
            if not isinstance(params, model_cls):
                message = (
                    f"Result route {name!r} requires {model_cls.__name__}, "
                    f"received {type(params).__name__}"
                )
                raise TypeError(message)
            result = handler(params)
            if result.failure:
                return r[str].from_failure(result)
            return r[str].ok(success_formatter(result.value))

        return m.Cli.ResultCommandRoute(
            name=name,
            help_text=metadata.help_text,
            model_cls=model_cls,
            handler=execute,
            success_type=success_type,
        )

    @staticmethod
    def styled_routes(
        routes: Sequence[p.Cli.ResultCommandRoute],
        *,
        success_type: c.Cli.MessageTypes,
    ) -> tuple[p.Cli.ResultCommandRoute, ...]:
        """Rebuild result routes with one success output style.

        The route model validates every rebuilt route, so an unknown style
        fails here. The received routes stay unchanged.

        Args:
            routes: Ordered result routes to restyle.
            success_type: Output style of a successful text value.

        Returns:
            New routes in the same order, differing only in ``success_type``.

        """
        return tuple(
            m.Cli.ResultCommandRoute(
                name=route.name,
                help_text=route.help_text,
                model_cls=route.model_cls,
                handler=route.handler,
                success_message=route.success_message,
                success_formatter=route.success_formatter,
                success_type=success_type,
            )
            for route in routes
        )

    @classmethod
    def register_result_command(
        cls,
        app: p.Cli.Application,
        *,
        route: p.Cli.ResultCommandRoute,
        settings: t.Cli.ModelLike | None = None,
    ) -> None:
        """Register a model command that normalizes `r[...]` CLI handling.

        Only the name and help register here. The route's model resolves and
        its options build when this command parses, so listing the
        application or running another command never pays for this one.

        Args:
            app: Application receiving the command.
            route: Result route describing the model and handler.
            settings: Optional model instance supplying current field values.

        """

        def build() -> t.Cli.CliCommand:
            model_cls = route.resolved_model_cls
            return cls._ModelCommand(
                handler=cls._build_route_executor(route),
                model_cls=model_cls,
                signature=cls._model_signature(model_cls, settings),
                settings=settings,
            )

        u.Cli.framework_register_route(
            app,
            name=route.name,
            help_text=route.help_text,
            build=build,
        )

    @classmethod
    def register_result_route(
        cls,
        app: p.Cli.Application,
        *,
        route: p.Cli.ResultCommandRoute,
    ) -> None:
        """Register a declarative result route on a Typer app.

        Args:
            app: Application receiving the route.
            route: Result route describing the model and handler.

        """
        cls.register_result_command(app, route=route)

    @classmethod
    def _build_route_executor(
        cls,
        route: p.Cli.ResultCommandRoute,
    ) -> p.Cli.ModelCommandHandler[t.Cli.ModelLike, bool]:
        """Adapt the existing heterogeneous route contract to the result executor.

        Returns:
            A model handler retaining the route's result and success formatting.

        """

        def execute(params: t.Cli.ModelLike) -> bool:
            result = route.handler(params)
            if result.failure:
                cls._exit_failure(r[t.Cli.ResultValue].from_failure(result))
            message = u.Cli.commands_resolve_success_message(
                result_value=result.value,
                success_message=route.success_message,
                success_formatter=route.success_formatter,
            )
            if message:
                u.Cli.commands_emit_success_message(message, route.success_type)
            return True

        return execute

    @classmethod
    def register_result_routes(
        cls,
        app: p.Cli.Application,
        routes: Sequence[p.Cli.ResultCommandRoute],
    ) -> None:
        """Register multiple heterogeneous result routes in one call.

        Args:
            app: Application receiving the routes.
            routes: Ordered result routes to register.

        """
        for route in routes:
            cls.register_result_route(app, route=route)

    @classmethod
    def register_result_group(
        cls,
        app: p.Cli.Application,
        *,
        name: str,
        help_text: str,
        routes: t.Cli.NullaryOperation[Sequence[p.Cli.ResultCommandRoute]],
    ) -> None:
        """Register a group whose routes are read when the group is used.

        Only the name and help register here. Listing the application or
        running a command outside the group never reads ``routes``.

        Args:
            app: Application receiving the group.
            name: Group name used on the command line.
            help_text: Group description shown in CLI help.
            routes: Zero-argument operation returning the ordered routes.

        """

        def build() -> p.Cli.Application:
            group = cls.create_group(name=name, help_text=help_text)
            cls.register_result_routes(group, routes())
            return group

        u.Cli.framework_register_group(app, name=name, help_text=help_text, build=build)

    @staticmethod
    def run_result_command[M: t.Cli.ModelLike, TResult](
        model_cls: t.ModelClass[M],
        handler: p.Cli.ResultCommandHandler[M, TResult],
        metadata: p.Cli.CommandMetadata,
        args: Sequence[str] | None = None,
        success_formatter: t.Cli.SuccessMessageFormatter[TResult] | None = None,
    ) -> int:
        """Run one model-backed command as the whole CLI and return its exit code.

        The application holds exactly this command and no callback, so the
        framework builds it as a single command: options follow the program
        name directly, with no subcommand token. ``metadata.name`` is the
        program and command name; an empty ``metadata.help_text`` makes the
        model's docstring the help. Without a ``success_formatter`` a
        successful run prints nothing. ``args=None`` reads ``sys.argv[1:]``.
        A domain failure prints its message once on stderr and returns
        ``c.Cli.EXIT_CODE_FAILURE``; a usage error keeps Click's message and
        ``c.Cli.EXIT_CODE_USAGE``. No ``SystemExit`` leaves this call.

        Example:
            >>> from flext_cli import c, cli, m, r
            >>> class Greeting(m.BaseModel):
            ...     \"\"\"Greet one person.\"\"\"
            ...
            ...     name: str
            >>> cli.run_result_command(
            ...     Greeting,
            ...     lambda request: r[str].ok(f"Hello, {request.name}!"),
            ...     m.Cli.CommandMetadata(name="greet"),
            ...     args=["--name", "Ada"],
            ...     success_formatter=str,
            ... ) == c.Cli.EXIT_CODE_SUCCESS
            ✅ Hello, Ada!
            True

        Args:
            model_cls: Request model whose fields become the command options.
            handler: Operation receiving the validated request.
            metadata: Program and command name, and the optional help.
            args: Command-line tokens; ``sys.argv[1:]`` when omitted.
            success_formatter: Renders a successful value; silent when omitted.

        Returns:
            The process exit code of the run.

        """
        owner = FlextCliCliResultRoutes
        command = m.Cli.CommandMetadata(
            name=metadata.name,
            help_text=metadata.help_text or cleandoc(model_cls.__doc__ or ""),
        )
        app = owner.create_group(help_text=command.help_text, name=command.name)
        owner.register_result_command(
            app,
            route=owner.result_route(
                metadata=command,
                model_cls=model_cls,
                handler=handler,
                success_formatter=(
                    (lambda _value: "")
                    if success_formatter is None
                    else success_formatter
                ),
            ),
        )
        return owner.finalize_result(
            owner.execute_app(app, prog_name=command.name, args=args),
        )

    @staticmethod
    def finalize_result[TResult](
        result: p.Result[TResult],
        *,
        failure_exit_code: int | None = None,
    ) -> int:
        """Finalize one public CLI Result into its output and exit code.

        A usage failure is expected input (ADR-001): it renders only through the
        framework's native help and keeps its exit code, with no log event. Any
        other failed final exit emits one FATAL through Core. ``execute_app``
        propagates the Result without this terminal emission.

        Args:
            result: Result whose failure renders through the error boundary.
            failure_exit_code: Explicit override for a non-usage failure; None
                preserves its native status or the default failure code.

        Returns:
            The resulting ``int``.

        """
        if result.success:
            return c.Cli.EXIT_CODE_SUCCESS
        if (usage_code := u.Cli.framework_report_usage_error(result)) is not None:
            return usage_code
        u.Cli.commands_emit_result_error(result)
        if failure_exit_code is not None:
            return failure_exit_code
        if result.error_data is not None:
            exit_code = result.error_data.get(c.Cli.PROCESS_EXIT_CODE_KEY)
            if (
                isinstance(exit_code, int)
                and not isinstance(exit_code, bool)
                and exit_code != c.Cli.EXIT_CODE_SUCCESS
            ):
                return exit_code
        return c.Cli.EXIT_CODE_FAILURE


__all__: list[str] = ["FlextCliCliResultRoutes"]
