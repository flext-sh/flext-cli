"""Headless recalculation and cache parity contract tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import shutil
from concurrent.futures import ThreadPoolExecutor

import flext_infra

import tests
from tests import c, p, u

pytestmark = flext_infra.FlextInfraTestRunner.nodes.mark.skipif(
    shutil.which(c.Cli.XLSX_RECALC_COMMAND[0]) is None,
    reason="LibreOffice (soffice) is not installed or available on PATH",
)


def _render_workbook() -> bytes:
    plan = tests.m.Cli.XlsxWorkbookPlan(
        sheets=(
            tests.m.Cli.XlsxSheetPlan(
                name="Input",
                cells=(
                    tests.m.Cli.XlsxCellPlan(
                        at=tests.m.Cli.XlsxCellAddress(row=1, column=1),
                        value=tests.m.Cli.XlsxIntegerValue(value=2),
                        style="Normal",
                    ),
                    tests.m.Cli.XlsxCellPlan(
                        at=tests.m.Cli.XlsxCellAddress(row=2, column=1),
                        value=tests.m.Cli.XlsxIntegerValue(value=3),
                        style="Normal",
                    ),
                ),
                tables=(),
                layout=tests.m.Cli.XlsxSheetLayoutPlan(),
                rules=tests.m.Cli.XlsxSheetRulesPlan(),
            ),
            tests.m.Cli.XlsxSheetPlan(
                name="Report",
                cells=(
                    tests.m.Cli.XlsxCellPlan(
                        at=tests.m.Cli.XlsxCellAddress(row=1, column=1),
                        value=tests.m.Cli.XlsxFormulaValue(value="=SUM(Input!A1:A2)"),
                        style="Normal",
                    ),
                    tests.m.Cli.XlsxCellPlan(
                        at=tests.m.Cli.XlsxCellAddress(row=2, column=1),
                        value=tests.m.Cli.XlsxFormulaValue(
                            value='=IF(Input!A1>100,"x","")'
                        ),
                        style="Normal",
                    ),
                ),
                tables=(),
                layout=tests.m.Cli.XlsxSheetLayoutPlan(),
                rules=tests.m.Cli.XlsxSheetRulesPlan(),
            ),
        ),
        defined_names=(),
    )
    result: p.Result[p.Cli.XlsxRenderResult] = u.Cli.xlsx_render(
        tests.m.Cli.XlsxRenderRequest(template=None, plan=plan),
    )
    tests.tm.that(result.success, eq=True, msg=result.error)
    content: bytes = result.value.content
    return content


def _numeric_cell_value(
    source: bytes,
    sheet_name: str,
    coordinate: str,
) -> p.Cli.XlsxIntegerValue | p.Cli.XlsxDecimalValue:
    snapshot = u.Cli.xlsx_snapshot(
        tests.m.Cli.XlsxSnapshotRequest(source=source, data_only=True),
    )
    tests.tm.that(snapshot.success, eq=True, msg=snapshot.error)
    for sheet in snapshot.value.sheets:
        if sheet.name != sheet_name:
            continue
        for cell in sheet.cells:
            if cell.coordinate == coordinate:
                value = cell.value
                if isinstance(
                    value, tests.m.Cli.XlsxIntegerValue | tests.m.Cli.XlsxDecimalValue
                ):
                    return value
                msg = f"Cell {sheet_name}!{coordinate} is not numeric: {value.kind}"
                tests.tm.reject(msg)
    msg = f"Cell {sheet_name}!{coordinate} not found in snapshot"
    return tests.tm.reject(msg)


class TestsFlextCliXlsxRecalc:
    """Behavioral contract validated by this module."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_xlsx_recalc_refreshes_formula_cache() -> None:
        """Recalculated bytes carry engine-computed cached values."""
        source = _render_workbook()
        recalculated = u.Cli.xlsx_recalc(tests.m.Cli.XlsxRecalcRequest(source=source))
        tests.tm.that(recalculated.success, eq=True, msg=recalculated.error)
        value = _numeric_cell_value(recalculated.value.content, "Report", "A1")
        tests.tm.that(value.value, eq=5)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_xlsx_recalc_parity_returns_validated_recalculated_content() -> None:
        """Public parity content carries the caches described by its evidence."""
        source = _render_workbook()
        report = u.Cli.xlsx_recalc_parity(
            tests.m.Cli.XlsxRecalcParityRequest(
                source=source, expected_formula_count=2
            ),
        )
        tests.tm.that(report.success, eq=True, msg=report.error)
        evidence = report.value
        tests.tm.ok(evidence.recalculated)
        tests.tm.that(evidence.formula_count, eq=2)
        tests.tm.that(evidence.error_cells, eq=())
        tests.tm.that(evidence.uncached_cells, eq=())
        tests.tm.that(evidence.empty_result_cells, eq=("Report!A2",))
        tests.tm.ok(evidence.ok)
        cached_value = _numeric_cell_value(evidence.content, "Report", "A1")
        tests.tm.that(cached_value.value, eq=5)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_xlsx_recalc_parity_detects_count_mismatch() -> None:
        """A wrong expected formula count flips the stored verdict."""
        source = _render_workbook()
        report = u.Cli.xlsx_recalc_parity(
            tests.m.Cli.XlsxRecalcParityRequest(
                source=source, expected_formula_count=9
            ),
        )
        tests.tm.that(report.success, eq=True, msg=report.error)
        tests.tm.that(report.value.formula_count, eq=2)
        tests.tm.fail(report.value.ok)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_xlsx_recalc_supports_concurrent_public_calls() -> None:
        """Concurrent callers receive independently recalculated workbooks."""
        source = _render_workbook()
        request = tests.m.Cli.XlsxRecalcRequest(source=source)

        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = tuple(
                executor.submit(u.Cli.xlsx_recalc, request) for _ in range(3)
            )
            results = tuple(future.result() for future in futures)
        for result in results:
            tests.tm.that(result.success, eq=True, msg=result.error)
            value = _numeric_cell_value(result.value.content, "Report", "A1")
            tests.tm.that(value.value, eq=5)
