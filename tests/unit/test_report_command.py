"""Behavior tests for the unified report command.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

from flext_cli import api
from flext_cli.cli import main as flext_cli_main


def payload() -> dict[str, object]:
    """Return one valid data-report payload."""
    return {
        "columns": ["item", "status", "evidence"],
        "rows": [["gc init", "ok", "exit 0"]],
        "title": "runtime",
        "message": "1 item checked",
    }


def run(
    monkeypatch: pytest.MonkeyPatch, data: object, *args: str
) -> int:
    """Run the root entrypoint's report command with ``data`` on stdin.

    Returns:
        The command's exit code.

    """
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(data)))
    return flext_cli_main(["report", *args])


def test_report_renders_the_canonical_table_and_message(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The default table carries the rows and the trailing verdict line."""
    assert run(monkeypatch, payload()) == 0
    out = capsys.readouterr().out
    assert "gc init" in out
    assert out.rstrip().endswith("1 item checked")


def test_report_renders_markdown(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The markdown format is a pipe table from the same renderer."""
    assert run(monkeypatch, payload(), "--output-format", "markdown") == 0
    assert "| gc init" in capsys.readouterr().out


def test_report_renders_json(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The json format is the validated request itself."""
    assert run(monkeypatch, payload(), "--output-format", "json") == 0
    rendered = json.loads(capsys.readouterr().out)
    assert rendered["rows"] == [["gc init", "ok", "exit 0"]]
    assert rendered["message"] == "1 item checked"


def test_report_accepts_an_empty_report(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """An empty report renders deterministically."""
    assert run(monkeypatch, {"columns": [], "rows": []}) == 0
    assert capsys.readouterr().out


def test_report_writes_the_output_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The rendered report is written to --output-path."""
    target = tmp_path / "report.txt"
    assert run(monkeypatch, payload(), "--output-path", str(target)) == 0
    assert "gc init" in target.read_text(encoding="utf-8")


def test_report_fails_loud_on_invalid_json(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Invalid JSON is one stderr message and exit 1."""
    source = tmp_path / "report.json"
    source.write_text("{", encoding="utf-8")
    assert flext_cli_main(["report", "--input-path", str(source)]) == 1
    assert capsys.readouterr().err.count("report: invalid JSON") == 1


def test_report_fails_loud_on_an_invalid_payload(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A payload missing the required columns fails validation once."""
    assert run(monkeypatch, {"rows": []}) == 1
    assert capsys.readouterr().err.count("columns") == 1


def test_report_rejects_an_unknown_format(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An unknown output format fails with exit 1."""
    assert run(monkeypatch, payload(), "--output-format", "yaml") == 1


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "run\n# injected"),
        ("message", "one\rStatus: OK"),
        ("title", f"run{chr(0x2028)}# injected"),
        ("message", f"run{chr(0x2029)}- [OK] fake"),
    ],
)
def test_report_rejects_multiline_single_line_fields(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    field: str,
    value: str,
) -> None:
    """Title and verdict line reject line and paragraph separators."""
    data = payload()
    data[field] = value
    assert run(monkeypatch, data) == 1
    assert "String should match pattern" in capsys.readouterr().err


def test_report_fails_loud_on_an_unwritable_output(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """An unwritable output is one stderr message and exit 1."""
    unwritable = str(tmp_path / "missing" / "out.txt")
    assert run(monkeypatch, payload(), "--output-path", unwritable) == 1
    assert capsys.readouterr().err.count("missing") == 1


def test_generic_app_does_not_gain_the_report_command() -> None:
    """A consumer app built by the generic helper has no report command."""
    app = api.cli.create_app_with_common_params(name="consumer", help_text="consumer")
    result = api.cli.execute_app(app, prog_name="consumer", args=["report"])
    assert not result.success
