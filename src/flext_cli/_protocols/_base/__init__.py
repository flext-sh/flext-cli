# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Protocols. Base package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._protocols._base.atomic_directory_chain import (
        FlextCliProtocolsBaseAtomicDirectoryChain,
    )
    from flext_cli._protocols._base.atomic_observations import (
        FlextCliProtocolsBaseAtomicObservations,
    )
    from flext_cli._protocols._base.atomic_paths import FlextCliProtocolsBaseAtomicPaths
    from flext_cli._protocols._base.atomic_physical_tree import (
        FlextCliProtocolsBaseAtomicPhysicalTree,
    )
    from flext_cli._protocols._base.cli_settings import FlextCliProtocolsBaseCliSettings
    from flext_cli._protocols._base.command_execution import (
        FlextCliProtocolsBaseCommandExecution,
    )
    from flext_cli._protocols._base.command_handlers import (
        FlextCliProtocolsBaseCommandHandlers,
    )
    from flext_cli._protocols._base.command_options import (
        FlextCliProtocolsBaseCommandOptions,
    )
    from flext_cli._protocols._base.command_routes import (
        FlextCliProtocolsBaseCommandRoutes,
    )
    from flext_cli._protocols._base.command_runner import (
        FlextCliProtocolsBaseCommandRunner,
    )
    from flext_cli._protocols._base.json_payloads import (
        FlextCliProtocolsBaseJsonPayloads,
    )
    from flext_cli._protocols._base.office_render import (
        FlextCliProtocolsBaseOfficeRender,
    )
    from flext_cli._protocols._base.process_handle import (
        FlextCliProtocolsBaseProcessHandle,
    )
    from flext_cli._protocols._base.prompt_session import (
        FlextCliProtocolsBasePromptSession,
    )
    from flext_cli._protocols._base.runtime_status import (
        FlextCliProtocolsBaseRuntimeStatus,
    )
    from flext_cli._protocols._base.table_config import FlextCliProtocolsBaseTableConfig
    from flext_cli._protocols._base.yaml_module import FlextCliProtocolsBaseYamlModule


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliProtocolsBaseAtomicDirectoryChain": ".atomic_directory_chain",
    "FlextCliProtocolsBaseAtomicObservations": ".atomic_observations",
    "FlextCliProtocolsBaseAtomicPaths": ".atomic_paths",
    "FlextCliProtocolsBaseAtomicPhysicalTree": ".atomic_physical_tree",
    "FlextCliProtocolsBaseCliSettings": ".cli_settings",
    "FlextCliProtocolsBaseCommandHandlers": ".command_handlers",
    "FlextCliProtocolsBaseCommandOptions": ".command_options",
    "FlextCliProtocolsBaseCommandExecution": ".command_execution",
    "FlextCliProtocolsBaseCommandRoutes": ".command_routes",
    "FlextCliProtocolsBaseCommandRunner": ".command_runner",
    "FlextCliProtocolsBaseJsonPayloads": ".json_payloads",
    "FlextCliProtocolsBaseOfficeRender": ".office_render",
    "FlextCliProtocolsBaseProcessHandle": ".process_handle",
    "FlextCliProtocolsBasePromptSession": ".prompt_session",
    "FlextCliProtocolsBaseRuntimeStatus": ".runtime_status",
    "FlextCliProtocolsBaseTableConfig": ".table_config",
    "FlextCliProtocolsBaseYamlModule": ".yaml_module",
}
__all__ = (
    "FlextCliProtocolsBaseAtomicDirectoryChain",
    "FlextCliProtocolsBaseAtomicObservations",
    "FlextCliProtocolsBaseAtomicPaths",
    "FlextCliProtocolsBaseAtomicPhysicalTree",
    "FlextCliProtocolsBaseCliSettings",
    "FlextCliProtocolsBaseCommandExecution",
    "FlextCliProtocolsBaseCommandHandlers",
    "FlextCliProtocolsBaseCommandOptions",
    "FlextCliProtocolsBaseCommandRoutes",
    "FlextCliProtocolsBaseCommandRunner",
    "FlextCliProtocolsBaseJsonPayloads",
    "FlextCliProtocolsBaseOfficeRender",
    "FlextCliProtocolsBaseProcessHandle",
    "FlextCliProtocolsBasePromptSession",
    "FlextCliProtocolsBaseRuntimeStatus",
    "FlextCliProtocolsBaseTableConfig",
    "FlextCliProtocolsBaseYamlModule",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
