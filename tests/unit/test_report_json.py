"""JSON-boundary behavior for the public report entrypoint.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import pytest

import tests
from tests import c


class TestsFlextCliReportJson:
    """JSON decoding preserves the strict data-report model contract."""

    @staticmethod
    @pytest.mark.parametrize("table_format", tuple(c.Cli.TabularFormat))
    def test_explicit_format_survives_json_and_matches_renderer(
        table_format: c.Cli.TabularFormat,
        tmp_path: Path,
    ) -> None:
        """Each format survives model JSON decoding and matches the CLI output."""
        request = tests.m.Cli.DataReportRequest(
            columns=("item",),
            rows=(("sample",),),
            table_format=table_format,
        )
        source = tmp_path / "input.json"
        target = tmp_path / "report.txt"
        source.write_text(request.model_dump_json(), encoding="utf-8")
        decoded = tests.m.Cli.DataReportRequest.model_validate_json(
            source.read_text(encoding="utf-8")
        )
        tests.tm.that(decoded.table_format is table_format, eq=True)

        status = tests.main([
            "report",
            "--input-path",
            str(source),
            "--output-path",
            str(target),
        ])

        tests.tm.that(status, eq=c.Cli.EXIT_CODE_SUCCESS)
        expected = tests.u.Cli.report_render(request)
        tests.tm.ok(expected)
        tests.tm.that(target.read_text(encoding="utf-8"), eq=expected.value)

    @staticmethod
    @pytest.mark.parametrize(
        ("field", "value"),
        [("table_format", "unsupported-format"), ("show_header", "false")],
    )
    def test_invalid_format_and_coerced_boolean_fail_without_output(
        field: str,
        value: str,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """JSON mode keeps invalid enum values and string booleans invalid."""
        values: tests.t.JsonMapping = {
            "columns": ["item"],
            "rows": [["sample"]],
            field: value,
        }
        source = tmp_path / "input.json"
        target = tmp_path / "report.txt"
        source.write_text(tests.u.to_json(values).decode(), encoding="utf-8")

        status = tests.main([
            "report",
            "--input-path",
            str(source),
            "--output-path",
            str(target),
        ])

        tests.tm.that(status, eq=c.Cli.EXIT_CODE_FAILURE)
        captured = capsys.readouterr()
        tests.tm.that(captured.err, has=field)
        tests.tm.that(captured.out, eq="")
        tests.tm.that(target.exists(), eq=False)
