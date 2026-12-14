"""Worksheet assembly for typed XLSX semantic snapshots.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal, cast

import flext_cli
from flext_cli import p
from flext_cli._utilities._xlsx import (
    FlextCliUtilitiesXlsxSnapshotStructure,
    FlextCliUtilitiesXlsxSnapshotValues,
)

if TYPE_CHECKING:
    from openpyxl.worksheet.worksheet import Worksheet


class FlextCliUtilitiesXlsxSnapshotSheet(
    FlextCliUtilitiesXlsxSnapshotValues,
    FlextCliUtilitiesXlsxSnapshotStructure,
):
    """Build one immutable worksheet snapshot from formula and value views."""

    # NOTE (multi-agent, mro-j2yt.1): formula structure remains authoritative
    # while data_only selects only the typed value exposed for each cell.
    @staticmethod
    def _snapshot_state(
        worksheet: Worksheet,
    ) -> p.Result[Literal["visible", "hidden", "veryHidden"]]:
        sheet_state: str = worksheet.sheet_state
        if sheet_state == "visible":
            return flext_cli.r[Literal["visible", "hidden", "veryHidden"]].ok("visible")
        if sheet_state == "hidden":
            return flext_cli.r[Literal["visible", "hidden", "veryHidden"]].ok("hidden")
        if sheet_state == "veryHidden":
            return flext_cli.r[Literal["visible", "hidden", "veryHidden"]].ok(
                "veryHidden"
            )
        return flext_cli.r[Literal["visible", "hidden", "veryHidden"]].fail(
            f"Unsupported worksheet state: {sheet_state}",
        )

    @classmethod
    def _snapshot_sheet(
        cls,
        formula_sheet: Worksheet,
        value_sheet: Worksheet,
        *,
        position: int,
    ) -> p.Result[flext_cli.m.Cli.XlsxSheetSnapshot]:
        try:
            snapshot = cls._snapshot_sheet_unchecked(
                formula_sheet,
                value_sheet,
                position=position,
            )
        except (TypeError, flext_cli.m.ValidationError, ValueError) as exc:
            return flext_cli.r[flext_cli.m.Cli.XlsxSheetSnapshot].fail(
                f"Worksheet snapshot failed ({exc.__class__.__name__}): {exc}",
                exception=exc,
            )
        return flext_cli.r[flext_cli.m.Cli.XlsxSheetSnapshot].ok(snapshot)

    @classmethod
    def _snapshot_sheet_unchecked(
        cls,
        formula_sheet: Worksheet,
        value_sheet: Worksheet,
        *,
        position: int,
    ) -> flext_cli.m.Cli.XlsxSheetSnapshot:
        if formula_sheet.title != value_sheet.title:
            msg = (
                f"Worksheet view mismatch: {formula_sheet.title} != {value_sheet.title}"
            )
            raise ValueError(msg)
        state = cls._require_success(cls._snapshot_state(formula_sheet))
        cells = cls._require_success(
            cls._snapshot_cells(
                formula_sheet,
                value_sheet,
                data_only=formula_sheet is not value_sheet,
            ),
        )
        tables = cls._require_success(cls._snapshot_tables(formula_sheet))
        rows = cls._require_success(cls._snapshot_rows(formula_sheet))
        columns = cls._require_success(cls._snapshot_columns(formula_sheet))
        conditional_formatting = cast(
            "p.Cli.XlsxConditionalFormattingList",
            formula_sheet.conditional_formatting,
        )
        merged_ranges = tuple(
            sorted(str(item) for item in formula_sheet.merged_cells.ranges),
        )
        legacy_password_hash = formula_sheet.protection.password
        if legacy_password_hash is not None and not isinstance(
            legacy_password_hash,
            str,
        ):
            msg = "Worksheet legacy protection hash is not textual"
            raise TypeError(msg)
        return flext_cli.m.Cli.XlsxSheetSnapshot(
            name=formula_sheet.title,
            position=position,
            state=state,
            max_row=formula_sheet.max_row,
            max_column=formula_sheet.max_column,
            cells=tuple(
                flext_cli.m.Cli.XlsxCellSnapshot.model_validate(
                    item, from_attributes=True
                )
                for item in cells
            ),
            tables=tuple(
                flext_cli.m.Cli.XlsxTableSnapshot.model_validate(
                    item, from_attributes=True
                )
                for item in tables
            ),
            row_dimensions=tuple(
                flext_cli.m.Cli.XlsxRowDimensionSnapshot.model_validate(
                    item, from_attributes=True
                )
                for item in rows
            ),
            column_dimensions=tuple(
                flext_cli.m.Cli.XlsxColumnDimensionSnapshot.model_validate(
                    item, from_attributes=True
                )
                for item in columns
            ),
            merged_ranges=merged_ranges,
            freeze_pane=formula_sheet.freeze_panes,
            auto_filter=formula_sheet.auto_filter.ref,
            protection=(
                flext_cli.m.Cli.XlsxSheetProtectionSnapshot(
                    enabled=formula_sheet.protection.sheet,
                    legacy_password_hash=legacy_password_hash,
                )
            ),
            formula_count=sum(item.formula is not None for item in cells),
            literal_count=sum(
                item.formula is None and item.value.kind != "blank" for item in cells
            ),
            data_validation_count=len(formula_sheet.data_validations.dataValidation),
            conditional_format_count=sum(
                len(conditional_formatting[entry]) for entry in conditional_formatting
            ),
            merge_count=len(merged_ranges),
        )


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxSnapshotSheet",)
