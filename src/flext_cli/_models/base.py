"""CLI Pydantic domain models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._models import (
    FlextCliModelsAtomicDirectoryChain,
    FlextCliModelsAtomicObservations,
    FlextCliModelsAtomicPaths,
    FlextCliModelsAtomicPhysicalTree,
    FlextCliModelsAtomicPublication,
    FlextCliModelsAtomicSymlink,
)
from flext_cli._models._base import (
    FlextCliModelsBaseCommandExecution,
    FlextCliModelsBaseCommandOptions,
    FlextCliModelsBaseCommandRoutes,
    FlextCliModelsBaseJsonPayloads,
    FlextCliModelsBaseOfficeRender,
    FlextCliModelsBasePromptSession,
    FlextCliModelsBaseRuntimeStatus,
    FlextCliModelsBaseTableConfig,
)


class FlextCliModelsBase(
    FlextCliModelsAtomicPublication,
    FlextCliModelsAtomicSymlink,
    FlextCliModelsBaseCommandExecution,
    FlextCliModelsAtomicPaths,
    FlextCliModelsBaseCommandRoutes,
    FlextCliModelsBaseTableConfig,
    FlextCliModelsBaseOfficeRender,
    FlextCliModelsBasePromptSession,
    FlextCliModelsBaseRuntimeStatus,
    FlextCliModelsBaseCommandOptions,
    FlextCliModelsBaseJsonPayloads,
    FlextCliModelsAtomicDirectoryChain,
    FlextCliModelsAtomicPhysicalTree,
    FlextCliModelsAtomicObservations,
):
    """Public facade for FlextCliModelsBase."""


__all__: list[str] = ["FlextCliModelsBase"]
