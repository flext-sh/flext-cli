# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Models. Base package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._models._base.command_execution import (
        FlextCliModelsBaseCommandExecution,
    )
    from flext_cli._models._base.command_options import FlextCliModelsBaseCommandOptions
    from flext_cli._models._base.command_routes import FlextCliModelsBaseCommandRoutes
    from flext_cli._models._base.json_payloads import FlextCliModelsBaseJsonPayloads
    from flext_cli._models._base.office_render import FlextCliModelsBaseOfficeRender
    from flext_cli._models._base.prompt_session import FlextCliModelsBasePromptSession
    from flext_cli._models._base.runtime_status import FlextCliModelsBaseRuntimeStatus
    from flext_cli._models._base.table_config import FlextCliModelsBaseTableConfig


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliModelsBaseCommandExecution": ".command_execution",
    "FlextCliModelsBaseCommandOptions": ".command_options",
    "FlextCliModelsBaseCommandRoutes": ".command_routes",
    "FlextCliModelsBaseJsonPayloads": ".json_payloads",
    "FlextCliModelsBaseOfficeRender": ".office_render",
    "FlextCliModelsBasePromptSession": ".prompt_session",
    "FlextCliModelsBaseRuntimeStatus": ".runtime_status",
    "FlextCliModelsBaseTableConfig": ".table_config",
}
__all__ = (
    "FlextCliModelsBaseCommandExecution",
    "FlextCliModelsBaseCommandOptions",
    "FlextCliModelsBaseCommandRoutes",
    "FlextCliModelsBaseJsonPayloads",
    "FlextCliModelsBaseOfficeRender",
    "FlextCliModelsBasePromptSession",
    "FlextCliModelsBaseRuntimeStatus",
    "FlextCliModelsBaseTableConfig",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
