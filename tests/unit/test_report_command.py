"""Behavior tests for the unified report command.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import io
import json
from pathlib import Path

import flext_infra
import pytest

import tests
from flext_cli import api
from flext_cli.cli import main as flext_cli_main
from flext_cli.report import report_command
from tests import c


def payload() -> dict[str, object]:
    """Return one valid data-report payload."""
    return {
        "columns": ["item", "status", "evidence"],
        "rows": [["gc init", "ok", "exit 0"]],
        "title": "runtime",
        "message": "1 item checked",
    }


def test_report_renders_the_canonical_table_and_message(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The command renders the table owner's output and its verdict line."""
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload())))
    assert flext_cli_main(["report"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("runtime\n")
    assert "item" in out
    assert "status" in out
    assert "gc init" in out
    assert out.endswith("\n\n1 item checked\n")


def test_report_accepts_an_empty_report(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """An empty report renders deterministically."""
    monkeypatch.setattr(
        "sys.stdin", io.StringIO(json.dumps({"columns": [], "rows": []}))
    )
    assert flext_cli_main(["report"]) == 0
    capsys.readouterr()


def test_report_writes_the_output_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The rendered report is written to --output-path."""
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload())))
    target = tmp_path / "report.txt"
    assert flext_cli_main(["report", "--output-path", str(target)]) == 0
    assert "gc init" in target.read_text(encoding="utf-8")


@flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("preserve_logging")
def test_report_fails_loud_on_invalid_json(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Invalid JSON retains its native cause in one FATAL and exits 1."""
    records: list[tests.p.LoggingRecord] = []
    tests.u.configure_structlog(
        settings=tests.m.StructlogOptions(
            async_logging=False, observers=(records.append,)
        ),
    )
    source = tmp_path / "report.json"
    source.write_text("{", encoding="utf-8")
    assert flext_cli_main(["report", "--input-path", str(source)]) == 1
    assert capsys.readouterr().err.count("report: invalid JSON") == 1
    terminal = [
        record for record in records if record.level == c.LogLevel.CRITICAL.lower()
    ]
    tests.tm.that(len(terminal), eq=1)
    tests.tm.that(terminal[0].exception, is_=c.ValidationError)
    tests.tm.ok(tests.tm.not_none(terminal[0].exception).__traceback__ is not None)
    tests.tm.that(terminal[0].message, has="report: invalid JSON")


@flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("preserve_logging")
def test_report_fails_loud_on_an_invalid_payload(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Missing required columns retain the native validation failure."""
    records: list[tests.p.LoggingRecord] = []
    tests.u.configure_structlog(
        settings=tests.m.StructlogOptions(
            async_logging=False, observers=(records.append,)
        ),
    )
    source = tmp_path / "report.json"
    source.write_text(json.dumps({"rows": []}), encoding="utf-8")
    assert flext_cli_main(["report", "--input-path", str(source)]) == 1
    tests.tm.that(capsys.readouterr().err, has="columns")
    terminal = [
        record for record in records if record.level == c.LogLevel.CRITICAL.lower()
    ]
    tests.tm.that(len(terminal), eq=1)
    tests.tm.that(terminal[0].exception, is_=c.ValidationError)
    tests.tm.ok(tests.tm.not_none(terminal[0].exception).__traceback__ is not None)
    tests.tm.that(terminal[0].message.count("columns"), eq=1)


@flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("preserve_logging")
def test_report_fails_loud_on_an_unwritable_output(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """An unwritable output retains the native I/O failure without effects."""
    records: list[tests.p.LoggingRecord] = []
    tests.u.configure_structlog(
        settings=tests.m.StructlogOptions(
            async_logging=False, observers=(records.append,)
        ),
    )
    source = tmp_path / "report.json"
    source.write_text(json.dumps(payload()), encoding="utf-8")
    unwritable = str(tmp_path / "missing" / "out.txt")
    assert (
        flext_cli_main([
            "report",
            "--input-path",
            str(source),
            "--output-path",
            unwritable,
        ])
        == 1
    )
    tests.tm.that(capsys.readouterr().err, has="missing")
    terminal = [
        record for record in records if record.level == c.LogLevel.CRITICAL.lower()
    ]
    tests.tm.that(len(terminal), eq=1)
    tests.tm.that(terminal[0].exception, is_=FileNotFoundError)
    tests.tm.ok(tests.tm.not_none(terminal[0].exception).__traceback__ is not None)
    tests.tm.that(terminal[0].message.count("missing"), eq=1)
    tests.tm.fail((tmp_path / "missing").exists())


def test_generic_app_does_not_gain_the_report_command() -> None:
    """A consumer app built by the generic helper has no report command."""
    app = api.cli.create_app_with_common_params(name="consumer", help_text="consumer")
    result = api.cli.execute_app(app, prog_name="consumer", args=["report"])
    assert not result.success
    assert "No such command 'report'" in (result.error or "")


@pytest.mark.parametrize(
    "separator",
    ["\n", "\r", "\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"],
)
@pytest.mark.parametrize("field", ["message", "title", "columns", "rows"])
def test_report_rejects_a_multiline_value(
    separator: str,
    field: str,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Any ``str.splitlines`` separator in any rendered value is rejected."""
    forged = f"ok{separator}| forged | row |"
    values: dict[str, object] = {
        "message": forged,
        "title": forged,
        "columns": [forged, "status", "evidence"],
        "rows": [[forged, "ok", "exit 0"]],
    }
    source = tmp_path / "report.json"
    source.write_text(
        json.dumps({**payload(), field: values[field]}),
        encoding="utf-8",
    )
    assert flext_cli_main(["report", "--input-path", str(source)]) == 1
    assert field in capsys.readouterr().err


@flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("preserve_logging")
def test_direct_report_command_call_fails_loud(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A direct call emits one FATAL with its cause and exits non-zero."""
    records: list[tests.p.LoggingRecord] = []
    tests.u.configure_structlog(
        settings=tests.m.StructlogOptions(
            async_logging=False, observers=(records.append,)
        ),
    )
    source = tmp_path / "report.json"
    source.write_text("{", encoding="utf-8")
    with pytest.raises(SystemExit) as raised:
        report_command(input_path=str(source))
    assert raised.value.code == 1
    assert capsys.readouterr().err.count("report: invalid JSON") == 1
    terminal = [
        record for record in records if record.level == c.LogLevel.CRITICAL.lower()
    ]
    tests.tm.that(len(terminal), eq=1)
    tests.tm.that(terminal[0].exception, is_=c.ValidationError)
    tests.tm.ok(tests.tm.not_none(terminal[0].exception).__traceback__ is not None)
    tests.tm.that(terminal[0].message, has="report: invalid JSON")
