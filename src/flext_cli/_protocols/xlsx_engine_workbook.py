"""Structural contracts for external workbook objects.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_cli import t

if TYPE_CHECKING:
    from collections.abc import Iterable
    from io import BytesIO


if TYPE_CHECKING:
    from flext_cli._protocols import FlextCliProtocolsXlsxEngineRules


class FlextCliProtocolsXlsxEngineWorkbook:
    """Narrow implementation protocols kept inside the XLSX adapter."""

    # NOTE (multi-agent, mro-j2yt.1): these objects never enter consumer APIs;
    # they exist only to type the external adapter without concrete annotations.
    @runtime_checkable
    class XlsxCellProtection(Protocol):
        locked: bool
        hidden: bool

    @runtime_checkable
    class XlsxComment(Protocol):
        width: int
        height: int

    @runtime_checkable
    class XlsxCell(Protocol):
        value: t.Cli.XlsxCellPrimitive
        style: str
        protection: FlextCliProtocolsXlsxEngineWorkbook.XlsxCellProtection
        comment: FlextCliProtocolsXlsxEngineWorkbook.XlsxComment | None
        hyperlink: str | None

    @runtime_checkable
    class XlsxDimension(Protocol):
        width: float | None
        height: float | None
        hidden: bool
        outline_level: int

    @runtime_checkable
    class XlsxRowDimensions(Protocol):
        def __getitem__(
            self,
            index: int,
            /,
        ) -> FlextCliProtocolsXlsxEngineWorkbook.XlsxDimension: ...

        def group(
            self,
            start: int,
            end: int,
            *,
            outline_level: int,
            hidden: bool,
        ) -> None: ...

    @runtime_checkable
    class XlsxColumnDimensions(Protocol):
        def __getitem__(
            self,
            index: str,
            /,
        ) -> FlextCliProtocolsXlsxEngineWorkbook.XlsxDimension: ...

        def group(
            self,
            start: str,
            end: str,
            *,
            outline_level: int,
            hidden: bool,
        ) -> None: ...

    @runtime_checkable
    class XlsxAutoFilter(Protocol):
        ref: str | None

    @runtime_checkable
    class XlsxDefinedNames(Protocol):
        def add(
            self,
            value: FlextCliProtocolsXlsxEngineWorkbook.XlsxDefinedName,
            /,
        ) -> None: ...

        def values(
            self,
        ) -> Iterable[FlextCliProtocolsXlsxEngineWorkbook.XlsxDefinedName]: ...

    @runtime_checkable
    class XlsxCalculation(Protocol):
        """Marker for external calculation properties."""

    @runtime_checkable
    class XlsxWorksheet(Protocol):
        title: str
        sheet_state: str
        freeze_panes: str | None
        auto_filter: FlextCliProtocolsXlsxEngineWorkbook.XlsxAutoFilter
        row_dimensions: FlextCliProtocolsXlsxEngineWorkbook.XlsxRowDimensions
        column_dimensions: FlextCliProtocolsXlsxEngineWorkbook.XlsxColumnDimensions

        def cell(
            self,
            row: int,
            column: int,
        ) -> FlextCliProtocolsXlsxEngineWorkbook.XlsxCell: ...

        def merge_cells(self, range_string: str) -> None: ...

        def add_table(
            self, table: FlextCliProtocolsXlsxEngineWorkbook.XlsxTable
        ) -> None: ...

        def add_data_validation(
            self,
            validation: FlextCliProtocolsXlsxEngineRules.XlsxDataValidation,
        ) -> None: ...

        def iter_rows(
            self,
        ) -> Iterable[Sequence[FlextCliProtocolsXlsxEngineWorkbook.XlsxCell]]: ...

    @runtime_checkable
    class XlsxWorkbook(Protocol):
        calculation: FlextCliProtocolsXlsxEngineWorkbook.XlsxCalculation
        defined_names: FlextCliProtocolsXlsxEngineWorkbook.XlsxDefinedNames
        named_styles: Sequence[str]
        sheetnames: Sequence[str]
        worksheets: Sequence[FlextCliProtocolsXlsxEngineWorkbook.XlsxWorksheet]

        def __getitem__(
            self,
            name: str,
            /,
        ) -> FlextCliProtocolsXlsxEngineWorkbook.XlsxWorksheet: ...

        def create_sheet(
            self,
            title: str,
        ) -> FlextCliProtocolsXlsxEngineWorkbook.XlsxWorksheet: ...

        def remove(
            self,
            worksheet: FlextCliProtocolsXlsxEngineWorkbook.XlsxWorksheet,
        ) -> None: ...

        def add_named_style(
            self,
            style: FlextCliProtocolsXlsxEngineRules.XlsxNamedStyle,
        ) -> None: ...

        def save(self, filename: BytesIO) -> None: ...

    @runtime_checkable
    class XlsxDefinedName(Protocol): ...

    @runtime_checkable
    class XlsxTable(Protocol): ...


__all__: tuple[str, ...] = ("FlextCliProtocolsXlsxEngineWorkbook",)
