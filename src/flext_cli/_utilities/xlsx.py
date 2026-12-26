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
    FlextCliUtilitiesXlsxRenderer,
    FlextCliUtilitiesXlsxCatalog,
    FlextCliUtilitiesXlsxRecalc,
    FlextCliUtilitiesXlsxDefinedNameValues,
    FlextCliUtilitiesXlsxFormulaCodec,
):
    """Compose the workbook operations through their shared XLSX bases."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsx",)
