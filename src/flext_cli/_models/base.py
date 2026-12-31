# AUTO-GENERATED FILE — Regenerate with: make check
"""CLI Pydantic domain models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._models import (
    FlextCliModelsAtomicPublication,
    FlextCliModelsAtomicSymlink,
)
from flext_cli._models._base import (
    FlextCliModelsBaseAtomicDirectoryChain,
    FlextCliModelsBaseAtomicObservations,
    FlextCliModelsBaseAtomicPaths,
    FlextCliModelsBaseAtomicPhysicalTree,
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
    FlextCliModelsBaseCommandExecution,
    FlextCliModelsBaseAtomicPaths,
    FlextCliModelsBaseCommandRoutes,
    FlextCliModelsBaseTableConfig,
    FlextCliModelsBaseOfficeRender,
    FlextCliModelsBasePromptSession,
    FlextCliModelsBaseRuntimeStatus,
    FlextCliModelsBaseCommandOptions,
    FlextCliModelsBaseJsonPayloads,
    FlextCliModelsBaseAtomicDirectoryChain,
    FlextCliModelsBaseAtomicPhysicalTree,
    FlextCliModelsBaseAtomicObservations,
    FlextCliModelsAtomicPublication,
    FlextCliModelsAtomicSymlink,
):
    """Public facade for FlextCliModelsBase."""


__all__: list[str] = ["FlextCliModelsBase"]
