# AUTO-GENERATED FILE — Regenerate with: make check
"""Engine values resolved on first operation.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_utilities/_xlsx/engine
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    import openpyxl
    import openpyxl.cell.cell
    import openpyxl.comments
    import openpyxl.formatting.rule
    import openpyxl.styles
    import openpyxl.styles.borders
    import openpyxl.styles.differential
    import openpyxl.styles.fills
    import openpyxl.styles.numbers
    import openpyxl.utils.cell
    import openpyxl.utils.exceptions
    import openpyxl.workbook.defined_name
    import openpyxl.workbook.properties
    import openpyxl.worksheet.datavalidation
    import openpyxl.worksheet.table
    import openpyxl.worksheet.worksheet
    import openpyxl.writer.excel

    Alignment = openpyxl.styles.Alignment
    Border = openpyxl.styles.Border
    CalcProperties = openpyxl.workbook.properties.CalcProperties
    Cell = openpyxl.cell.cell.Cell
    Color = openpyxl.styles.Color
    Comment = openpyxl.comments.Comment
    DataValidation = openpyxl.worksheet.datavalidation.DataValidation
    DefinedName = openpyxl.workbook.defined_name.DefinedName
    DifferentialStyle = openpyxl.styles.differential.DifferentialStyle
    ExcelWriter = openpyxl.writer.excel.ExcelWriter
    Fill = openpyxl.styles.fills.Fill
    Font = openpyxl.styles.Font
    GradientFill = openpyxl.styles.GradientFill
    IllegalCharacterError = openpyxl.utils.exceptions.IllegalCharacterError
    InvalidFileException = openpyxl.utils.exceptions.InvalidFileException
    MergedCell = openpyxl.cell.cell.MergedCell
    NamedStyle = openpyxl.styles.NamedStyle
    NumberFormat = openpyxl.styles.numbers.NumberFormat
    PatternFill = openpyxl.styles.fills.PatternFill
    Protection = openpyxl.styles.Protection
    Rule = openpyxl.formatting.rule.Rule
    Side = openpyxl.styles.borders.Side
    Stop = openpyxl.styles.fills.Stop
    Table = openpyxl.worksheet.table.Table
    TableStyleInfo = openpyxl.worksheet.table.TableStyleInfo
    Workbook = openpyxl.Workbook
    Worksheet = openpyxl.worksheet.worksheet.Worksheet
    absolute_coordinate = openpyxl.utils.cell.absolute_coordinate
    builtin_format_id = openpyxl.styles.numbers.builtin_format_id
    column_index_from_string = openpyxl.utils.cell.column_index_from_string
    get_column_letter = openpyxl.utils.cell.get_column_letter
    load_workbook = openpyxl.load_workbook
    quote_sheetname = openpyxl.utils.cell.quote_sheetname
    range_boundaries = openpyxl.utils.cell.range_boundaries

__getattr__, __dir__ = install_lazy_exports(
    __name__,
    globals(),
    {
        "Alignment": "openpyxl.styles",
        "Border": "openpyxl.styles",
        "CalcProperties": "openpyxl.workbook.properties",
        "Cell": "openpyxl.cell.cell",
        "Color": "openpyxl.styles",
        "Comment": "openpyxl.comments",
        "DataValidation": "openpyxl.worksheet.datavalidation",
        "DefinedName": "openpyxl.workbook.defined_name",
        "DifferentialStyle": "openpyxl.styles.differential",
        "ExcelWriter": "openpyxl.writer.excel",
        "Fill": "openpyxl.styles.fills",
        "Font": "openpyxl.styles",
        "GradientFill": "openpyxl.styles",
        "IllegalCharacterError": "openpyxl.utils.exceptions",
        "InvalidFileException": "openpyxl.utils.exceptions",
        "MergedCell": "openpyxl.cell.cell",
        "NamedStyle": "openpyxl.styles",
        "NumberFormat": "openpyxl.styles.numbers",
        "PatternFill": "openpyxl.styles.fills",
        "Protection": "openpyxl.styles",
        "Rule": "openpyxl.formatting.rule",
        "Side": "openpyxl.styles.borders",
        "Stop": "openpyxl.styles.fills",
        "Table": "openpyxl.worksheet.table",
        "TableStyleInfo": "openpyxl.worksheet.table",
        "Workbook": "openpyxl",
        "Worksheet": "openpyxl.worksheet.worksheet",
        "absolute_coordinate": "openpyxl.utils.cell",
        "builtin_format_id": "openpyxl.styles.numbers",
        "column_index_from_string": "openpyxl.utils.cell",
        "get_column_letter": "openpyxl.utils.cell",
        "load_workbook": "openpyxl",
        "quote_sheetname": "openpyxl.utils.cell",
        "range_boundaries": "openpyxl.utils.cell",
    },
)
