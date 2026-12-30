# AUTO-GENERATED FILE — Regenerate with: make check
"""Private MRO composition for generic XLSX models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._models._xlsx import (
    FlextCliModelsXlsxArchive,
    FlextCliModelsXlsxCatalog,
    FlextCliModelsXlsxCells,
    FlextCliModelsXlsxLayout,
    FlextCliModelsXlsxRecalc,
    FlextCliModelsXlsxRules,
    FlextCliModelsXlsxSnapshot,
    FlextCliModelsXlsxStyles,
    FlextCliModelsXlsxTables,
    FlextCliModelsXlsxValidation,
    FlextCliModelsXlsxWorkbook,
)


class FlextCliModelsXlsx(
    FlextCliModelsXlsxSnapshot,
    FlextCliModelsXlsxRecalc,
    FlextCliModelsXlsxWorkbook,
    FlextCliModelsXlsxArchive,
    FlextCliModelsXlsxCatalog,
    FlextCliModelsXlsxRules,
    FlextCliModelsXlsxValidation,
    FlextCliModelsXlsxTables,
    FlextCliModelsXlsxLayout,
    FlextCliModelsXlsxStyles,
    FlextCliModelsXlsxCells,
):
    """Canonical private XLSX model namespace."""

    # NOTE (multi-agent, mro-j2yt.1): snapshot declarations join the existing
    # XLSX namespace without a parallel public model surface.


__all__: tuple[str, ...] = ("FlextCliModelsXlsx",)
