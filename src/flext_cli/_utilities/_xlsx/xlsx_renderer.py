"""Generic model-driven XLSX renderer.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core import r

import flext_cli
from flext_cli._utilities._xlsx import (
    FlextCliUtilitiesXlsxCells,
    FlextCliUtilitiesXlsxLayout,
    FlextCliUtilitiesXlsxRules,
    FlextCliUtilitiesXlsxTables,
    FlextCliUtilitiesXlsxWorkbookPlan,
)

if TYPE_CHECKING:
    from openpyxl import Workbook
    from openpyxl.worksheet.worksheet import Worksheet


class FlextCliUtilitiesXlsxRenderer(
    FlextCliUtilitiesXlsxRules,
    FlextCliUtilitiesXlsxWorkbookPlan,
    FlextCliUtilitiesXlsxCells,
    FlextCliUtilitiesXlsxTables,
    FlextCliUtilitiesXlsxLayout,
):
    """Render one immutable workbook plan into XLSX bytes."""

    # NOTE (multi-agent, mro-j2yt.1): Rules precedes WorkbookPlan so the shared
    # style spine linearizes Builders -> Readers -> WorkbookIo consistently.
    # NOTE (multi-agent, mro-j2yt.1): stage order is canonical and fail-loud;
    # later stages never run after an earlier mutation reports failure.
    @classmethod
    def _render_sheet(
        cls,
        workbook: Workbook,
        plan: flext_cli.p.Cli.XlsxSheetPlan,
        table_names: frozenset[str],
    ) -> flext_cli.p.Result[frozenset[str]]:
        if plan.name not in workbook.sheetnames:
            return r[frozenset[str]].fail(
                f"{flext_cli.c.Cli.XlsxError.SHEET_MISSING}: {plan.name}",
            )
        # mro-j47u (codex): workbook planning creates only Worksheet instances.
        worksheet = workbook[plan.name]
        cells = cls._apply_cells(
            worksheet,
            plan.cells,
            frozenset(workbook.named_styles),
        )
        if cells.failure:
            return r[frozenset[str]].from_failure(cells)
        tables = cls._apply_tables(worksheet, plan.tables, table_names)
        if tables.failure:
            return r[frozenset[str]].from_failure(tables)
        return cls._finish_sheet(worksheet, plan, tables.value)

    @classmethod
    def _finish_sheet(
        cls,
        worksheet: Worksheet,
        plan: flext_cli.p.Cli.XlsxSheetPlan,
        table_names: frozenset[str],
    ) -> flext_cli.p.Result[frozenset[str]]:
        """Apply the layout and then the rules stage of one rendered sheet.

        Returns:
            The workbook table names after this sheet, or the first stage
            failure.

        """
        layout = cls._apply_layout(worksheet, plan.layout)
        if layout.failure:
            return r[frozenset[str]].from_failure(layout)
        rules = cls._apply_rules(worksheet, plan.rules)
        if rules.failure:
            return r[frozenset[str]].from_failure(rules)
        return r[frozenset[str]].ok(table_names)

    @classmethod
    def render_workbook(
        cls,
        request: flext_cli.p.Cli.XlsxRenderRequest,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxRenderResult]:
        """Render typed sheets, names, styles, and rules into workbook bytes.

        Returns:
            The resulting ``p.Result[p.Cli.XlsxRenderResult]``.

        """
        workbook_result = cls._workbook_for_request(request)
        if workbook_result.failure:
            return r[flext_cli.p.Cli.XlsxRenderResult].from_failure(workbook_result)
        workbook = workbook_result.value
        table_names: frozenset[str] = frozenset()
        for sheet in request.plan.sheets:
            rendered = cls._render_sheet(workbook, sheet, table_names)
            if rendered.failure:
                return r[flext_cli.p.Cli.XlsxRenderResult].from_failure(rendered)
            table_names = rendered.value
        names = cls._apply_defined_names(workbook, request.plan.defined_names)
        if names.failure:
            return r[flext_cli.p.Cli.XlsxRenderResult].from_failure(names)
        content = cls._serialize_workbook(workbook)
        if content.failure:
            return r[flext_cli.p.Cli.XlsxRenderResult].from_failure(content)
        return r[flext_cli.p.Cli.XlsxRenderResult].ok(
            flext_cli.m.Cli.XlsxRenderResult.model_validate({
                "content": content.value,
                "plan": request.plan,
            }),
        )


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxRenderer",)
