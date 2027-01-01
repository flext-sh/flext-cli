"""Creation of applications and registration of their commands and groups.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import typer

from flext_cli._utilities._framework import (
    FlextCliUtilitiesFrameworkApplication,
    FlextCliUtilitiesFrameworkRoutes,
)

if TYPE_CHECKING:
    from flext_cli import p, t


class FlextCliUtilitiesFrameworkRegistration:
    """Create applications and register what they run."""

    @staticmethod
    def framework_create_app(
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
        return FlextCliUtilitiesFrameworkApplication(
            typer.Typer(name=name, help=help_text, add_completion=add_completion),
            name=name,
        )

    @staticmethod
    def framework_add_group(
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
        FlextCliUtilitiesFrameworkApplication.unwrap(application).add_typer(
            group, name=name
        )

    @staticmethod
    def framework_register_group(
        application: p.Cli.Application,
        *,
        name: str,
        help_text: str,
        build: t.Cli.NullaryOperation[p.Cli.Application],
    ) -> None:
        """Register one named group whose commands build when it parses.

        Listing the application, rendering its help, or running a command
        outside the group never calls ``build``.

        Args:
            application: Parent application receiving the group.
            name: Group name used on the command line.
            help_text: Group description shown in CLI help.
            build: Zero-argument builder returning the group application.

        Raises:
            ValueError: If the group has no name; Typer would merge its
                commands into the parent without parsing the group.

        """
        if not name:
            msg = "A command group that builds on its first use requires a name"
            raise ValueError(msg)

        def commands() -> FlextCliUtilitiesFrameworkApplication:
            # Typer evaluates a callback's annotations in the callback's module.
            return FlextCliUtilitiesFrameworkApplication.unwrap(build())

        FlextCliUtilitiesFrameworkApplication.unwrap(application).backend.add_typer(
            typer.Typer(
                name=name,
                help=help_text,
                cls=FlextCliUtilitiesFrameworkRoutes.RouteGroup,
                callback=commands,
            ),
            name=name,
        )

    @staticmethod
    def framework_register_callback(
        application: p.Cli.Application,
        callback: t.Cli.CliCommand,
    ) -> None:
        """Register one application callback.

        Args:
            application: Application owning the callback.
            callback: Callback invoked before command dispatch.

        """
        _ = FlextCliUtilitiesFrameworkApplication.unwrap(application).callback()(
            callback
        )

    @staticmethod
    def framework_register_command(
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
        _ = FlextCliUtilitiesFrameworkApplication.unwrap(application).command(
            name, help_text=help_text
        )(command)

    @staticmethod
    def framework_register_route(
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
        _ = FlextCliUtilitiesFrameworkApplication.unwrap(application).backend.command(
            name,
            help=help_text,
            cls=FlextCliUtilitiesFrameworkRoutes.RouteCommand,
        )(build)


__all__: list[str] = ["FlextCliUtilitiesFrameworkRegistration"]
