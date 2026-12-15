"""Public typed defined-name value resolution for XLSX bytes.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from flext_core import r
from openpyxl.cell.cell import Cell
from openpyxl.workbook.defined_name import DefinedName

import flext_cli
from flext_cli import m
from flext_cli._utilities._xlsx import (
    FlextCliUtilitiesXlsxSnapshotValues,
    FlextCliUtilitiesXlsxWorkbookIo,
)

if TYPE_CHECKING:
    from openpyxl.worksheet.worksheet import Worksheet


class FlextCliUtilitiesXlsxDefinedNameValues(
    FlextCliUtilitiesXlsxSnapshotValues,
    FlextCliUtilitiesXlsxWorkbookIo,
):
    """Resolve one workbook defined name to typed cached cell values."""

    # NOTE (mro-uz8p): consumers ask for a defined name and receive the cached
    # values of its cell extent; workbook parsing stays inside this boundary so
    # no consumer re-implements openpyxl range resolution.
    @classmethod
    def resolve_defined_name_values(
        cls,
        request: flext_cli.p.Cli.XlsxDefinedNameValuesRequest,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxDefinedNameValuesResult]:
        """Read cached values for a defined name from data-only workbook bytes.

        Returns:
            The resulting ``p.Result[p.Cli.XlsxDefinedNameValuesResult]``.

        """
        try:
            return cls._defined_name_values_unchecked(request)
        except (TypeError, m.ValidationError, ValueError) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return r[flext_cli.p.Cli.XlsxDefinedNameValuesResult].fail(
                f"{flext_cli.c.Cli.XlsxError.DEFINED_NAME_INVALID}: {detail}",
            )

    @classmethod
    def _defined_name_values_unchecked(
        cls,
        request: flext_cli.p.Cli.XlsxDefinedNameValuesRequest,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxDefinedNameValuesResult]:
        loaded = cls._load_workbook(request.source, data_only=True)
        if loaded.failure:
            return (
                r[flext_cli.p.Cli.XlsxDefinedNameValuesResult]
                .from_failure(loaded)
                .map_error(
                    lambda error: (
                        f"{flext_cli.c.Cli.XlsxError.DEFINED_NAME_INVALID}: "
                        f"{error.strip()}"
                    ),
                )
            )
        workbook = loaded.value
        defined_name = workbook.defined_names.get(request.name)
        if not isinstance(defined_name, DefinedName):
            return r[flext_cli.p.Cli.XlsxDefinedNameValuesResult].fail(
                f"{flext_cli.c.Cli.XlsxError.DEFINED_NAME_MISSING}: {request.name}",
            )
        cells: tuple[m.Cli.XlsxDefinedNameCell, ...] = ()
        for sheet_title, coordinate in defined_name.destinations:
            resolved = cls._destination_cells(workbook[sheet_title], coordinate)
            if resolved.failure:
                return r[flext_cli.p.Cli.XlsxDefinedNameValuesResult].from_failure(
                    resolved
                )
            cells = (*cells, *resolved.value)
        if not cells:
            return r[flext_cli.p.Cli.XlsxDefinedNameValuesResult].fail(
                f"{flext_cli.c.Cli.XlsxError.DEFINED_NAME_INVALID}: "
                f"{request.name} resolves to no worksheet cells",
            )
        return r[flext_cli.p.Cli.XlsxDefinedNameValuesResult].ok(
            m.Cli.XlsxDefinedNameValuesResult(
                name=request.name,
                cells=tuple(
                    m.Cli.XlsxDefinedNameCell.model_validate(item, from_attributes=True)
                    for item in cells
                ),
            ),
        )

    @classmethod
    def _destination_cells(
        cls,
        worksheet: Worksheet,
        coordinate: str,
    ) -> flext_cli.p.Result[tuple[m.Cli.XlsxDefinedNameCell, ...]]:
        cells: tuple[m.Cli.XlsxDefinedNameCell, ...] = ()
        selection = worksheet[coordinate]
        for cell in cls._flatten_cells(selection):
            cell_value = cell.value
            if cell_value is not None and not isinstance(
                cell_value,
                (str, int, float, bool, Decimal, date, datetime),
            ):
                return r[tuple[m.Cli.XlsxDefinedNameCell, ...]].fail(
                    f"{flext_cli.c.Cli.XlsxError.DEFINED_NAME_INVALID}: "
                    f"{cell_value.__class__.__name__} at {cell.coordinate}",
                )
            value = cls._require_success(
                cls._snapshot_value(cell_value, formula_view=False),
            )
            cells = (
                *cells,
                m.Cli.XlsxDefinedNameCell.model_validate({
                    "sheet": worksheet.title,
                    "coordinate": cell.coordinate,
                    "value": value,
                }),
            )
        return r[tuple[m.Cli.XlsxDefinedNameCell, ...]].ok(cells)

    @staticmethod
    def _flatten_cells(
        selection: Cell | tuple[Cell | tuple[Cell, ...], ...],
    ) -> tuple[Cell, ...]:
        if isinstance(selection, Cell):
            return (selection,)
        flattened: tuple[Cell, ...] = ()
        for item in selection:
            flattened = (
                *flattened,
                *FlextCliUtilitiesXlsxDefinedNameValues._flatten_cells(item),
            )
        return flattened


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxDefinedNameValues",)
