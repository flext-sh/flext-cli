# AUTO-GENERATED FILE — Regenerate with: make check
"""FlextCli protocol definitions - Structural typing contracts.

The generated model-protocol holders mirror the m.Cli models; composing them
here publishes each projected contract on p.Cli beside the authored ones.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._protocols import (
    FlextCliProtocolsAtomicPublication,
    FlextCliProtocolsAtomicSymlink,
)
from flext_cli._protocols._base import (
    FlextCliProtocolsBaseAtomicDirectoryChain,
    FlextCliProtocolsBaseAtomicObservations,
    FlextCliProtocolsBaseAtomicPaths,
    FlextCliProtocolsBaseAtomicPhysicalTree,
    FlextCliProtocolsBaseCommandExecution,
    FlextCliProtocolsBaseCommandOptions,
    FlextCliProtocolsBaseCommandRoutes,
    FlextCliProtocolsBaseJsonPayloads,
    FlextCliProtocolsBaseOfficeRender,
    FlextCliProtocolsBasePromptSession,
    FlextCliProtocolsBaseRuntimeStatus,
    FlextCliProtocolsBaseTableConfig,
    FlextCliProtocolsBaseYamlModule,
)


class FlextCliProtocolsBase(
    FlextCliProtocolsBaseCommandExecution,
    FlextCliProtocolsBaseAtomicPaths,
    FlextCliProtocolsBaseCommandRoutes,
    FlextCliProtocolsBaseTableConfig,
    FlextCliProtocolsBaseOfficeRender,
    FlextCliProtocolsBasePromptSession,
    FlextCliProtocolsBaseRuntimeStatus,
    FlextCliProtocolsBaseCommandOptions,
    FlextCliProtocolsBaseJsonPayloads,
    FlextCliProtocolsBaseAtomicDirectoryChain,
    FlextCliProtocolsBaseAtomicPhysicalTree,
    FlextCliProtocolsBaseAtomicObservations,
    FlextCliProtocolsBaseYamlModule,
    FlextCliProtocolsAtomicPublication,
    FlextCliProtocolsAtomicSymlink,
):
    """Public facade for FlextCliProtocolsBase."""


__all__: list[str] = ["FlextCliProtocolsBase"]
