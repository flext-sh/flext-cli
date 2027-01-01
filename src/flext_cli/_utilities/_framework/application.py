"""Typer application behind the neutral ``p.Cli.Application`` contract.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    import typer

    from flext_cli import p, t


class FlextCliUtilitiesFrameworkApplication:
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
        if not isinstance(group, FlextCliUtilitiesFrameworkApplication):
            msg = "CLI group was not created by flext_cli"
            raise TypeError(msg)
        self._app.add_typer(group.backend, name=name)

    @staticmethod
    def unwrap(
        application: p.Cli.Application,
    ) -> FlextCliUtilitiesFrameworkApplication:
        """Return the private application or fail on a foreign implementation.

        Returns:
            The private application or fail on a foreign implementation.

        Raises:
            TypeError: If CLI application was not created by flext_cli.

        """
        if not isinstance(application, FlextCliUtilitiesFrameworkApplication):
            msg = "CLI application was not created by flext_cli"
            raise TypeError(msg)
        return application


__all__: list[str] = ["FlextCliUtilitiesFrameworkApplication"]
