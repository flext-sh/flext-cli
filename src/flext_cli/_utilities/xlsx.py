# AUTO-GENERATED FILE — Regenerate with: make check
"""Lightweight public utility boundary for generic XLSX bytes.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._xlsx import (
    FlextCliUtilitiesXlsxCatalog,
    FlextCliUtilitiesXlsxDefinedNameValues,
    FlextCliUtilitiesXlsxFormulaCodec,
    FlextCliUtilitiesXlsxRecalc,
    FlextCliUtilitiesXlsxRenderer,
)


class FlextCliUtilitiesXlsx(
    FlextCliUtilitiesXlsxCatalog,
    FlextCliUtilitiesXlsxDefinedNameValues,
    FlextCliUtilitiesXlsxFormulaCodec,
    FlextCliUtilitiesXlsxRecalc,
    FlextCliUtilitiesXlsxRenderer,
):
    """Compose the workbook operations through their shared XLSX bases."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsx",)
