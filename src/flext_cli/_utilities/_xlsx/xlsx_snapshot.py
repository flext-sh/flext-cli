"""Public typed semantic snapshot operation for XLSX bytes.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_cli
from flext_cli import m
from flext_cli._utilities._xlsx import (
    FlextCliUtilitiesXlsxSnapshotSheet,
    FlextCliUtilitiesXlsxWorkbookIo,
)


class FlextCliUtilitiesXlsxSnapshot(
    FlextCliUtilitiesXlsxSnapshotSheet,
    FlextCliUtilitiesXlsxWorkbookIo,
):
    """Expose vendor-independent workbook parity evidence."""

    # NOTE (multi-agent, mro-j2yt.1): the formula view owns structure and
    # counts; a second data-only view supplies cached values only when asked.
    @classmethod
    def snapshot_workbook(
        cls,
        request: flext_cli.p.Cli.XlsxSnapshotRequest,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxWorkbookSnapshot]:
        """Inspect workbook bytes into one immutable semantic snapshot.

        Returns:
            The resulting ``p.Result[p.Cli.XlsxWorkbookSnapshot]``.

        """
        try:
            snapshot = cls._snapshot_workbook(request)
        except (TypeError, m.ValidationError, ValueError) as exc:
            return flext_cli.r[flext_cli.p.Cli.XlsxWorkbookSnapshot].fail(
                f"Workbook snapshot failed ({exc.__class__.__name__}): {exc}",
                exception=exc,
            )
        return snapshot.map_error(
            lambda error: f"Workbook snapshot failed: {error}",
        )

    @classmethod
    def _snapshot_workbook(
        cls,
        request: flext_cli.p.Cli.XlsxSnapshotRequest,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxWorkbookSnapshot]:
        formula_result = cls._load_workbook(request.source, data_only=False)
        if formula_result.failure:
            return flext_cli.r[flext_cli.p.Cli.XlsxWorkbookSnapshot].from_failure(
                formula_result
            )
        formula_workbook = formula_result.value
        value_workbook = formula_workbook
        if request.data_only:
            value_result = cls._load_workbook(request.source, data_only=True)
            if value_result.failure:
                return flext_cli.r[flext_cli.p.Cli.XlsxWorkbookSnapshot].from_failure(
                    value_result
                )
            value_workbook = value_result.value
        if len(formula_workbook.worksheets) != len(value_workbook.worksheets):
            msg = "Formula and value workbook views have different sheet counts"
            raise ValueError(msg)
        sheets: tuple[m.Cli.XlsxSheetSnapshot, ...] = ()
        for position, (formula_sheet, value_sheet) in enumerate(
            zip(formula_workbook.worksheets, value_workbook.worksheets, strict=True),
            start=1,
        ):
            sheet = cls._require_success(
                cls._snapshot_sheet(formula_sheet, value_sheet, position=position),
            )
            sheets = (*sheets, sheet)
        defined_names = cls._require_success(cls._snapshot_names(formula_workbook))
        snapshot = m.Cli.XlsxWorkbookSnapshot(
            data_only=request.data_only,
            sheets=tuple(
                m.Cli.XlsxSheetSnapshot.model_validate(item, from_attributes=True)
                for item in sheets
            ),
            defined_names=tuple(
                m.Cli.XlsxDefinedNameSnapshot.model_validate(item, from_attributes=True)
                for item in defined_names
            ),
            named_styles=tuple(formula_workbook.named_styles),
            formula_count=sum(item.formula_count for item in sheets),
            literal_count=sum(item.literal_count for item in sheets),
        )
        return flext_cli.r[flext_cli.p.Cli.XlsxWorkbookSnapshot].ok(snapshot)


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxSnapshot",)
