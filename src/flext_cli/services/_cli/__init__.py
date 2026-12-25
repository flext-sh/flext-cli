# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli.services. Cli package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli.services._cli.app_execution import FlextCliCliAppExecution
    from flext_cli.services._cli.command_groups import FlextCliCliCommandGroups
    from flext_cli.services._cli.model_commands import FlextCliCliModelCommands
    from flext_cli.services._cli.model_options import FlextCliCliModelOptions
    from flext_cli.services._cli.result_routes import FlextCliCliResultRoutes
    from flext_cli.services._cli.service_routes import FlextCliCliServiceRoutes


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliCliAppExecution": ".app_execution",
    "FlextCliCliCommandGroups": ".command_groups",
    "FlextCliCliModelCommands": ".model_commands",
    "FlextCliCliModelOptions": ".model_options",
    "FlextCliCliResultRoutes": ".result_routes",
    "FlextCliCliServiceRoutes": ".service_routes",
}
__all__ = (
    "FlextCliCliAppExecution",
    "FlextCliCliCommandGroups",
    "FlextCliCliModelCommands",
    "FlextCliCliModelOptions",
    "FlextCliCliResultRoutes",
    "FlextCliCliServiceRoutes",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
