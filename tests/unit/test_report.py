"""Behavioral tests for the generic data report facade ``u.Cli.report_*``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import tests


class TestsFlextCliDataReport:
    """Contract of the generic data report render/emit owner."""

    @staticmethod
    def test_report_render_renders_title_headers_and_rows() -> None:
        """The rendered table carries the column labels and row values."""
        request = tests.m.Cli.DataReportRequest(
            columns=("bead", "action"),
            rows=[["aihub-1", "land"], ["aihub-2", "clean"]],
            title="wip next",
        )
        rendered = tests.u.Cli.report_render(request)
        tests.tm.that(rendered.success, truth=True)
        tests.tm.that("bead" in rendered.value, truth=True)
        tests.tm.that("aihub-1" in rendered.value, truth=True)
        tests.tm.that("clean" in rendered.value, truth=True)
        tests.tm.that(rendered.value.splitlines()[0], eq="wip next")

    @staticmethod
    def test_report_render_accepts_an_empty_report() -> None:
        """An empty report renders deterministically without failing."""
        rendered = tests.u.Cli.report_render(
            tests.m.Cli.DataReportRequest(columns=(), rows=())
        )
        tests.tm.that(rendered.success, truth=True)

    @staticmethod
    def test_report_render_appends_the_message_after_the_table() -> None:
        """The declared message is the trailing verdict line of the report."""
        rendered = tests.u.Cli.report_render(
            tests.m.Cli.DataReportRequest(
                columns=("item",),
                rows=[["auditar-contabil"]],
                message="0 falhas na auditoria contábil real",
            )
        )
        tests.tm.that(rendered.success, truth=True)
        lines = rendered.value.splitlines()
        tests.tm.that(lines[-1], eq="0 falhas na auditoria contábil real")
        tests.tm.that(
            any("auditar-contabil" in line for line in lines[:-1]), truth=True
        )
        tests.tm.that(rendered.value.endswith("\n"), truth=True)
