"""Public typed A1 range parsing contract tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import tests


class TestsFlextCliXlsxRange:
    """Behavioral contract validated by this module."""

    @staticmethod
    def test_xlsx_parse_range_returns_typed_concrete_bounds() -> None:
        """Absolute and single-cell A1 inputs return canonical range models."""
        area = tests.u.Cli.xlsx_parse_range(
            tests.m.Cli.XlsxParseRangeRequest(reference="$B$2:D4")
        )
        single = tests.u.Cli.xlsx_parse_range(
            tests.m.Cli.XlsxParseRangeRequest(reference="A1")
        )

        tests.tm.ok(area.success)
        tests.tm.that(area.value.first.row, eq=2)
        tests.tm.that(area.value.first.column, eq=2)
        tests.tm.that(area.value.last.row, eq=4)
        tests.tm.that(area.value.last.column, eq=4)
        tests.tm.ok(single.success)
        tests.tm.that(single.value.first, eq=single.value.last)

    @staticmethod
    def test_xlsx_parse_range_fails_loud_for_non_concrete_or_inverted_input() -> None:
        """Invalid, whole-column, and inverted references never synthesize bounds."""
        for reference in ("not-a-range", "A:B", "B2:A1"):
            result = tests.u.Cli.xlsx_parse_range(
                tests.m.Cli.XlsxParseRangeRequest(reference=reference)
            )

            tests.tm.ok(result.failure)
            tests.tm.ok("xlsx_range_invalid" in (result.error or ""))

    @staticmethod
    def test_xlsx_format_reference_exposes_every_typed_rendering_mode() -> None:
        """Public formatting covers relative, absolute, qualified, collapsed refs."""
        area = tests.m.Cli.XlsxCellRange(
            first=tests.m.Cli.XlsxCellAddress(row=2, column=2),
            last=tests.m.Cli.XlsxCellAddress(row=4, column=4),
        )
        relative_request = tests.m.Cli.XlsxFormatReferenceRequest(
            area=area,
            absolute=False,
            collapse_single_cell=True,
        )
        absolute_request = tests.m.Cli.XlsxFormatReferenceRequest(
            area=area,
            sheet="Sales Q1",
            absolute=True,
            collapse_single_cell=False,
        )

        relative = tests.u.Cli.xlsx_format_reference(relative_request)
        absolute = tests.u.Cli.xlsx_format_reference(absolute_request)

        tests.tm.ok(relative.success)
        tests.tm.that(relative.value.reference, eq="B2:D4")
        tests.tm.that(absolute.value.reference, eq="'Sales Q1'!$B$2:$D$4")
        tests.tm.ok(absolute.success)

    @staticmethod
    def test_xlsx_format_reference_collapses_equal_bounds_and_rejects_inversion() -> (
        None
    ):
        """Single-cell collapse is exact while invalid ordering fails loudly."""
        single = tests.m.Cli.XlsxCellRange(
            first=tests.m.Cli.XlsxCellAddress(row=1, column=1),
            last=tests.m.Cli.XlsxCellAddress(row=1, column=1),
        )
        inverted = tests.m.Cli.XlsxCellRange(
            first=tests.m.Cli.XlsxCellAddress(row=3, column=2),
            last=tests.m.Cli.XlsxCellAddress(row=1, column=1),
        )

        collapsed = tests.u.Cli.xlsx_format_reference(
            tests.m.Cli.XlsxFormatReferenceRequest(
                area=single,
                sheet="O'Brien",
                absolute=True,
                collapse_single_cell=True,
            ),
        )
        expanded = tests.u.Cli.xlsx_format_reference(
            tests.m.Cli.XlsxFormatReferenceRequest(
                area=single,
                absolute=False,
                collapse_single_cell=False,
            ),
        )
        invalid = tests.u.Cli.xlsx_format_reference(
            tests.m.Cli.XlsxFormatReferenceRequest(
                area=inverted,
                absolute=False,
                collapse_single_cell=False,
            ),
        )

        tests.tm.that(collapsed.value.reference, eq="'O''Brien'!$A$1")
        tests.tm.that(expanded.value.reference, eq="A1:A1")
        tests.tm.ok(invalid.failure)
        tests.tm.ok("xlsx_range_invalid" in (invalid.error or ""))


__all__: tuple[str, ...] = ()
