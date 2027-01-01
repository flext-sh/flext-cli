"""Typer commands and groups that build when they parse.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, override

import typer
from typer.core import TyperCommand, TyperGroup

from flext_cli._utilities._framework import FlextCliUtilitiesFrameworkApplication

if TYPE_CHECKING:
    from flext_cli import t


class FlextCliUtilitiesFrameworkRoutes:
    """Own the command classes that a registration selects."""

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
                cls=FlextCliUtilitiesFrameworkRoutes.TypedContextCommand,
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

    class RouteGroup(TyperGroup):
        """Group listed by name and help whose commands build when it parses.

        Its registered callback takes no parameters and returns the application
        holding the commands. Typer parses a group before it renders its help,
        completes, or runs one of its commands, and never when it only lists it.
        """

        @override
        def parse_args(self, ctx: typer.Context, args: list[str]) -> list[str]:
            """Build the commands and parse the arguments of the group.

            Returns:
                The arguments left for the chosen command.

            """
            if self.callback is not None:
                application = FlextCliUtilitiesFrameworkApplication.unwrap(
                    self.callback()
                )
                self.commands = typer.main.get_group(application.backend).commands
                self.callback = None
            return super().parse_args(ctx, args)


__all__: list[str] = ["FlextCliUtilitiesFrameworkRoutes"]
