"""Canonical cell and range reference helpers for XLSX plans.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_core import r
from openpyxl.utils.cell import (
    absolute_coordinate,
    get_column_letter,
    quote_sheetname,
    range_boundaries,
)

import flext_cli


class FlextCliUtilitiesXlsxAddresses:
    """Translate validated one-based addresses into Excel references."""

    # NOTE (multi-agent, mro-j2yt.1): address rendering is implementation
    # policy, shared by cells, layout, tables, names, and worksheet rules.
    @staticmethod
    def _cell_ref(address: flext_cli.p.Cli.XlsxCellAddress) -> str:
        return f"{get_column_letter(address.column)}{address.row}"

    @classmethod
    def _range_ref(cls, area: flext_cli.p.Cli.XlsxCellRange) -> str:
        if area.first.row > area.last.row or area.first.column > area.last.column:
            msg = (
                "XLSX range starts after it ends: "
                f"{cls._cell_ref(area.first)}:{cls._cell_ref(area.last)}"
            )
            raise ValueError(msg)
        return f"{cls._cell_ref(area.first)}:{cls._cell_ref(area.last)}"

    @classmethod
    def _absolute_range_ref(cls, area: flext_cli.p.Cli.XlsxCellRange) -> str:
        reference: str = absolute_coordinate(cls._range_ref(area))
        return reference

    @staticmethod
    def _column_ref(index: int) -> str:
        reference: str = get_column_letter(index)
        return reference

    @staticmethod
    def _sheet_ref(name: str) -> str:
        reference: str = quote_sheetname(name)
        return reference

    @classmethod
    def _format_reference(
        cls, request: flext_cli.p.Cli.XlsxFormatReferenceRequest
    ) -> str:
        if request.collapse_single_cell and request.area.first == request.area.last:
            reference = cls._cell_ref(request.area.first)
            if request.absolute:
                reference = cls._absolute_range_ref(request.area).partition(":")[0]
        elif request.absolute:
            reference = cls._absolute_range_ref(request.area)
        else:
            reference = cls._range_ref(request.area)
        if request.sheet is not None:
            reference = f"{cls._sheet_ref(request.sheet)}!{reference}"
        return reference

    @staticmethod
    def _range_failure(
        detail: str,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxCellRange]:
        return r[flext_cli.p.Cli.XlsxCellRange].fail(
            f"{flext_cli.c.Cli.XlsxError.RANGE_INVALID}: {detail}"
        )

    @classmethod
    def parse_cell_range(
        cls,
        request: flext_cli.p.Cli.XlsxParseRangeRequest,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxCellRange]:
        """Parse one concrete A1 cell/range through the XLSX adapter.

        Returns:
            The resulting ``p.Result[p.Cli.XlsxCellRange]``.

        """
        try:
            first_column, first_row, last_column, last_row = range_boundaries(
                request.reference,
            )
        except (TypeError, ValueError) as exc:
            detail = str(exc).strip() or request.reference
            return r[flext_cli.p.Cli.XlsxCellRange].fail(
                f"{flext_cli.c.Cli.XlsxError.RANGE_INVALID}: {detail}",
                exception=exc,
            )
        if (
            first_column is None
            or first_row is None
            or last_column is None
            or last_row is None
        ):
            return cls._range_failure(request.reference)
        if first_column > last_column or first_row > last_row:
            return cls._range_failure(request.reference)
        return r[flext_cli.p.Cli.XlsxCellRange].ok(
            flext_cli.m.Cli.XlsxCellRange(
                first=flext_cli.m.Cli.XlsxCellAddress(
                    row=first_row, column=first_column
                ),
                last=flext_cli.m.Cli.XlsxCellAddress(row=last_row, column=last_column),
            ),
        )

    # mro-j2yt.1 (xlsx_reference_api): keep vendor formatting behind cli.
    @classmethod
    def format_cell_reference(
        cls,
        request: flext_cli.p.Cli.XlsxFormatReferenceRequest,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxReference]:
        """Format one validated range as a canonical Excel reference.

        Returns:
            The resulting ``p.Result[p.Cli.XlsxReference]``.

        """
        try:
            reference = cls._format_reference(request)
        except (TypeError, ValueError) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return r[flext_cli.p.Cli.XlsxReference].fail(
                f"{flext_cli.c.Cli.XlsxError.RANGE_INVALID}: {detail}",
            )
        return r[flext_cli.p.Cli.XlsxReference].ok(
            flext_cli.m.Cli.XlsxReference(reference=reference)
        )


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxAddresses",)
