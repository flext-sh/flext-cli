"""Structural contracts for external XLSX rules and style components.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable


class FlextCliProtocolsWorkbookEngineRules:
    """Narrow protocols for objects created by the workbook adapter."""

    # NOTE (multi-agent, mro-j2yt.1): protocols expose only operations required
    # by the generic plan and never leak vendor classes to consumers.
    @runtime_checkable
    class XlsxDataValidation(Protocol):
        def add(self, cell_range: str) -> None: ...

    @runtime_checkable
    class XlsxConditionalFormatting(Protocol):
        def add(
            self,
            cell_range: str,
            rule: FlextCliProtocolsWorkbookEngineRules.XlsxRule,
        ) -> None: ...

    @runtime_checkable
    class XlsxRule(Protocol):
        """Marker for conditional-format rules."""

    @runtime_checkable
    class XlsxNamedStyle(Protocol):
        name: str
        font: FlextCliProtocolsWorkbookEngineRules.XlsxFont
        fill: FlextCliProtocolsWorkbookEngineRules.XlsxFill
        border: FlextCliProtocolsWorkbookEngineRules.XlsxBorder
        alignment: FlextCliProtocolsWorkbookEngineRules.XlsxAlignment
        number_format: str

    @runtime_checkable
    class XlsxFont(Protocol): ...

    @runtime_checkable
    class XlsxFill(Protocol): ...

    @runtime_checkable
    class XlsxBorder(Protocol): ...

    @runtime_checkable
    class XlsxAlignment(Protocol): ...


__all__: tuple[str, ...] = ("FlextCliProtocolsWorkbookEngineRules",)
