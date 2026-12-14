"""Prepare an exact workbook surface from one validated XLSX plan.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from openpyxl import Workbook
from openpyxl.workbook.properties import CalcProperties
from openpyxl.worksheet.worksheet import Worksheet

import flext_cli
from flext_cli._utilities._xlsx import (
    FlextCliUtilitiesXlsxStyleCodec,
    FlextCliUtilitiesXlsxWorkbookIo,
)

if TYPE_CHECKING:
    from flext_cli import p


# mro-j47u (kimi): utilities consume local facades only, never private modules.


class FlextCliUtilitiesXlsxWorkbookPlan(
    FlextCliUtilitiesXlsxStyleCodec,
    FlextCliUtilitiesXlsxWorkbookIo,
):
    """Load visual resources and recreate the exact planned sheet graph."""

    # NOTE (multi-agent, mro-j2yt.1): template sheets and names are discarded;
    # only visual resources survive, so stale document content cannot leak.
    @staticmethod
    def _validate_plan(plan: p.Cli.XlsxWorkbookPlan) -> p.Result[bool]:
        sheet_names: frozenset[str] = frozenset()
        style_names: frozenset[str] = frozenset()
        defined_names: frozenset[str] = frozenset()
        table_names: frozenset[str] = frozenset()
        for sheet in plan.sheets:
            if sheet.name in sheet_names:
                return flext_cli.r[bool].fail(
                    f"{flext_cli.c.Cli.XlsxError.DUPLICATE_SHEET}: {sheet.name}"
                )
            sheet_names = sheet_names.union((sheet.name,))
            for table in sheet.tables:
                if table.name in table_names:
                    return flext_cli.r[bool].fail(
                        f"{flext_cli.c.Cli.XlsxError.DUPLICATE_TABLE}: {table.name}",
                    )
                table_names = table_names.union((table.name,))
        for style in plan.named_styles:
            if style.name in style_names:
                return flext_cli.r[bool].fail(
                    f"Duplicate named style in plan: {style.name}"
                )
            style_names = style_names.union((style.name,))
        for item in plan.defined_names:
            if item.name in defined_names:
                return flext_cli.r[bool].fail(
                    f"{flext_cli.c.Cli.XlsxError.DUPLICATE_DEFINED_NAME}: {item.name}",
                )
            defined_names = defined_names.union((item.name,))
        return flext_cli.r[bool].ok(value=True)

    @classmethod
    def _workbook_for_request(
        cls,
        request: p.Cli.XlsxRenderRequest,
    ) -> p.Result[Workbook]:
        validation = cls._validate_plan(request.plan)
        if validation.failure:
            return flext_cli.r[Workbook].from_failure(validation)
        if request.template is None:
            workbook = cls._new_workbook()
        else:
            loaded = cls._load_workbook(request.template)
            if loaded.failure:
                return flext_cli.r[Workbook].from_failure(loaded)
            workbook = loaded.value
        try:
            return cls._prepare_workbook(workbook, request.plan)
        except (KeyError, TypeError, ValueError) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return flext_cli.r[Workbook].fail(
                f"{flext_cli.c.Cli.XlsxError.RENDER_FAILED}: {detail}",
                exception=exc,
            )

    @classmethod
    def _prepare_workbook(
        cls,
        workbook: Workbook,
        plan: p.Cli.XlsxWorkbookPlan,
    ) -> p.Result[Workbook]:
        for worksheet in tuple(workbook.worksheets):
            workbook.remove(worksheet)
        for chartsheet in tuple(workbook.chartsheets):
            workbook.remove(chartsheet)
        workbook.defined_names.clear()
        for spec in plan.named_styles:
            if spec.name not in workbook.named_styles:
                workbook.add_named_style(cls._named_style(spec))
        for sheet in plan.sheets:
            created = workbook.create_sheet(sheet.name)
            if not isinstance(created, Worksheet):
                return flext_cli.r[Workbook].fail(
                    f"Worksheet creation failed: {sheet.name}"
                )
        full = plan.full_calculation_on_load
        workbook.calculation = CalcProperties(
            calcMode=flext_cli.c.Cli.XLSX_DEFAULT_CALCULATION_MODE,
            fullCalcOnLoad=full,
            forceFullCalc=full,
            calcOnSave=full,
        )
        return flext_cli.r[Workbook].ok(workbook)


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxWorkbookPlan",)
