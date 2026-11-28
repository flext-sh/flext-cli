# AUTO-GENERATED FILE — Regenerate with: make check
"""FLEXT CLI example protocols.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, runtime_checkable

from examples._protocols import (
    ExamplesFlextCliProtocolsExamplesAdvanced,
    ExamplesFlextCliProtocolsExamplesCommon,
    ExamplesFlextCliProtocolsExamplesDatabase,
)
from flext_cli import FlextCliProtocols

if TYPE_CHECKING:
    from collections.abc import Callable


class ExamplesFlextCliProtocols(
    FlextCliProtocols,
    ExamplesFlextCliProtocolsExamplesAdvanced,
    ExamplesFlextCliProtocolsExamplesCommon,
    ExamplesFlextCliProtocolsExamplesDatabase,
):
    """Public examples protocol facade extending flext-cli protocols."""

    class Examples(
        ExamplesFlextCliProtocolsExamplesAdvanced,
        ExamplesFlextCliProtocolsExamplesCommon,
        ExamplesFlextCliProtocolsExamplesDatabase,
    ):
        """Examples namespace mirroring ``m.Examples`` structural contracts."""

    @runtime_checkable
    class GroupWithCommands(Protocol):
        """Protocol for command group objects with command decorator.

        Business Rule:
        ──────────────
        Typer groups provide command() decorator for registering commands.
        This protocol defines the interface needed by plugins.

        Audit Implications:
        ───────────────────
        - Groups are created by group() decorator
        - Commands are registered using command() decorator on groups
        """

        def command(
            self,
            *args: str,
            **kwargs: str,
        ) -> Callable[[Callable[..., None]], Callable[..., None]]:
            """Create a command decorator."""
            ...

    @runtime_checkable
    class CliMainWithGroups(GroupWithCommands, Protocol):
        """Protocol for a CLI entrypoint with group and command decorators.

        Business Rule:
        ──────────────
        Typer CLI applications provide group() and command() decorators for
        organizing commands. This protocol defines the interface needed by plugins.

        Audit Implications:
        ───────────────────
        - Plugins must check hasattr() before calling group()/command()
        - Runtime protocol checks keep the plugin contract independent
          from Typer internals
        """

        def group(
            self,
            *args: str,
            **kwargs: str,
        ) -> Callable[[Callable[..., None]], Callable[..., None]]:
            """Create a command group decorator."""
            ...


p = ExamplesFlextCliProtocols

__all__: list[str] = ["ExamplesFlextCliProtocols", "p"]
