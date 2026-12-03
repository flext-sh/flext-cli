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
from flext_cli.report import parse, render, report_command


def payload() -> dict[str, object]:
    """Return one valid report payload."""
    return {
        "title": "run",
        "status": "warn",
        "summary": "one section",
        "sections": [
            {
                "name": "runtime",
                "items": [{"item": "gc init", "status": "ok", "evidence": "exit 0"}],
            }
        ],
    }


def test_render_markdown_carries_heading_verdicts_and_evidence() -> None:
    """Test render markdown carries heading verdicts and evidence."""
    text = render(payload(), "markdown")
    assert text.startswith("# run\n")
    assert "Status: WARN" in text
    assert "> one section" in text
    assert "## runtime" in text
    assert "- [OK] gc init — exit 0" in text


def test_render_json_returns_the_normalized_payload() -> None:
    """Test render json returns the normalized payload."""
    rendered = json.loads(render(payload(), "json"))
    assert rendered["status"] == "warn"
    assert rendered["sections"][0]["items"][0] == {
        "item": "gc init",
        "status": "ok",
        "evidence": "exit 0",
    }


def test_parse_normalizes_padding_and_verdict_case() -> None:
    """Test parse normalizes padding and verdict case."""
    data = payload()
    data["title"] = "  run  "
    data["status"] = "WARN"
    data["sections"] = [
        {"name": " runtime ", "items": [{"item": " init ", "status": "OK"}]}
    ]
    report = parse(data)
    assert report.title == "run"
    assert report.status == "warn"
    assert report.sections[0].name == "runtime"
    assert report.sections[0].items[0].status == "ok"


def test_render_rejects_an_unknown_format() -> None:
    """Test render rejects an unknown format."""
    with pytest.raises(ValueError, match="unsupported format"):
        render(payload(), "yaml")


@pytest.mark.parametrize("field", ["title", "status"])
def test_parse_requires_the_report_fields(field: str) -> None:
    """Test parse requires the report fields."""
    data = payload()
    del data[field]
    with pytest.raises(ValueError, match="Field required"):
        parse(data)


def test_parse_requires_each_item_verdict() -> None:
    """Test parse requires each item verdict."""
    data = payload()
    data["sections"] = [{"name": "runtime", "items": [{"item": "gc init"}]}]
    with pytest.raises(ValueError, match="Field required"):
        parse(data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "run\n# injected"),
        ("summary", "one\rStatus: OK"),
    ],
)
def test_parse_rejects_multiline_single_line_fields(field: str, value: str) -> None:
    """Test parse rejects multiline single line fields."""
    data = payload()
    data[field] = value
    with pytest.raises(ValueError, match="String should match pattern"):
        parse(data)


@pytest.mark.parametrize(
    ("value", "match"),
    [
        ("run\u2028# injected", "String should match pattern"),
        ("run\x85Status: OK", "String should match pattern"),
        ("loud", "Input should be"),
    ],
)
def test_parse_rejects_unicode_separators_and_unknown_verdicts(
    value: str, match: str
) -> None:
    """Test parse rejects unicode separators and unknown verdicts."""
    data = payload()
    if value == "loud":
        data["status"] = value
    else:
        data["title"] = value
    with pytest.raises(ValueError, match=match):
        parse(data)


def test_parse_rejects_multiline_item_and_section_fields() -> None:
    """Test parse rejects multiline item and section fields."""
    data = payload()
    data["sections"] = [
        {
            "name": "runtime\n## injected",
            "items": [
                {"item": "gc init", "status": "ok", "evidence": "exit 0\n- [OK] fake"},
            ],
        },
    ]
    with pytest.raises(ValueError, match="String should match pattern"):
        parse(data)


def test_report_command_renders_a_file_and_writes_the_output(tmp_path: Path) -> None:
    """Test report command renders a file and writes the output."""
    source = tmp_path / "report.json"
    source.write_text(json.dumps(payload()), encoding="utf-8")
    target = tmp_path / "report.md"
    assert report_command(str(source), "markdown", str(target)) is None
    assert target.read_text(encoding="utf-8").startswith("# run\n")


def test_report_command_reads_stdin_and_writes_stdout(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Test report command reads stdin and writes stdout."""
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload())))
    assert flext_cli_main(["report", "--output-format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["title"] == "run"


def test_report_command_fails_loud_on_invalid_payload(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Test report command fails loud on invalid payload."""
    source = tmp_path / "report.json"
    source.write_text("{", encoding="utf-8")
    assert flext_cli_main(["report", "--input-path", str(source)]) == 1
    assert capsys.readouterr().err.count("report: invalid JSON") == 1


def test_report_command_fails_loud_on_an_unwritable_output(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Test report command fails loud on an unwritable output."""
    source = tmp_path / "report.json"
    source.write_text(json.dumps(payload()), encoding="utf-8")
    unwritable = str(tmp_path / "missing" / "out.md")
    args = ["report", "--input-path", str(source), "--output-path", unwritable]
    assert flext_cli_main(args) == 1
    assert capsys.readouterr().err.count("missing") == 1


def test_root_entrypoint_registers_report(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Test root entrypoint registers report."""
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload())))
    assert flext_cli_main(["report"]) == 0
    assert "Status: WARN" in capsys.readouterr().out


def test_generic_app_does_not_gain_the_report_command() -> None:
    """Test a consumer app built by the generic helper has no report command."""
    app = api.cli.create_app_with_common_params(name="consumer", help_text="consumer")
    result = api.cli.execute_app(app, prog_name="consumer", args=["report"])
    assert not result.success
