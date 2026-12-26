"""Strict scalar aliases for the generic XLSX boundary.

Validation types retain the XLSX wire vocabulary, independent of CQRS actions.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import datetime as dt
from decimal import Decimal
from io import BytesIO
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from openpyxl import Workbook
    from openpyxl.cell.cell import Cell, MergedCell
    from openpyxl.styles import Color
    from openpyxl.styles.borders import Side
    from openpyxl.styles.styleable import StyleableObject
    from openpyxl.worksheet.worksheet import Worksheet


if TYPE_CHECKING:
    from openpyxl.formatting.rule import Rule
    from openpyxl.styles import Alignment, Border, Font, GradientFill, NamedStyle
    from openpyxl.styles.differential import DifferentialStyle
    from openpyxl.styles.fills import Fill, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation


class FlextCliTypesXlsx:
    """XLSX primitives that do not depend on workbook implementations."""

    if TYPE_CHECKING:
        type XlsxWorksheet = Worksheet
        type XlsxWorkbook = Workbook
        type XlsxEngineCell = Cell
        type XlsxMergedCell = MergedCell
        type XlsxEngineColor = Color
        type XlsxEngineSide = Side
        type XlsxStyleableObject = StyleableObject

    # NOTE (multi-agent, mro-j2yt.1): structured workbook payloads remain
    # Pydantic models; this facet contains only scalar and stream aliases.
    type XlsxCellPrimitive = (
        str | int | float | bool | Decimal | dt.date | dt.datetime | None
    )
    type XlsxBinaryStream = BytesIO
    type XlsxMemberNames = tuple[str, ...]
    type XlsxCalcMode = Literal["auto", "autoNoTable", "manual", "none"]
    type XlsxXmlTokens = frozenset[str | None]
    type XlsxComparisonOperator = Literal[
        "between",
        "equal",
        "greaterThan",
        "greaterThanOrEqual",
        "lessThan",
        "lessThanOrEqual",
        "notBetween",
        "notEqual",
    ]
    type XlsxValidationType = Literal[
        "custom",
        "date",
        "decimal",
        "list",
        "textLength",
        "time",
        "whole",
    ]
    type XlsxArchiveViolationKind = Literal[
        "defined_name",
        "duplicate_member",
        "member",
        "member_count",
        "member_prefix",
        "member_size",
        "required_member",
        "style_protection",
        "total_size",
        "worksheet_count",
        "worksheet_tag",
    ]
    type XlsxUnderlineStyle = Literal[
        "single",
        "double",
        "singleAccounting",
        "doubleAccounting",
    ]

    if TYPE_CHECKING:
        type XlsxEngineAlignment = Alignment
        type XlsxEngineBorder = Border
        type XlsxEngineDataValidation = DataValidation
        type XlsxEngineDifferentialStyle = DifferentialStyle
        type XlsxEngineFill = Fill
        type XlsxEngineFont = Font
        type XlsxEngineGradientFill = GradientFill
        type XlsxEngineNamedStyle = NamedStyle
        type XlsxEnginePatternFill = PatternFill
        type XlsxEngineRule = Rule


__all__: tuple[str, ...] = ("FlextCliTypesXlsx",)
