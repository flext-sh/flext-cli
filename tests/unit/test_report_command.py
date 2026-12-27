"""Behavior tests for the unified report command.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import io
import json
from importlib.metadata import distribution
from pathlib import Path
from typing import cast

import pytest

from tests import FlextCli, c, m, p, report_command, t, tm, u


@pytest.fixture
def run_report_cli() -> t.Cli.CliCommand[int]:
    """Load the installed console entry when a test exercises dispatch.

    Returns:
        The registered command entry point.

    """
    (entry,) = distribution(c.Cli.FLEXT_CLI).entry_points.select(
        group="console_scripts",
        name=c.Cli.FLEXT_CLI,
    )
    return cast("t.Cli.CliCommand[int]", entry.load())


def payload() -> dict[str, object]:
    """Return one valid data-report payload."""
    return {
        "columns": ["item", "status", "evidence"],
        "rows": [["gc init", "ok", "exit 0"]],
        "title": "runtime",
        "message": "1 item checked",
    }


def test_report_renders_the_canonical_table_and_message(
    run_report_cli: t.Cli.CliCommand[int],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The command renders the table owner's output and its verdict line."""
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload())))
    assert run_report_cli(["report"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("runtime\n")
    assert "item" in out
    assert "status" in out
    assert "gc init" in out
    assert out.endswith("\n\n1 item checked\n")


def test_report_accepts_an_empty_report(
    run_report_cli: t.Cli.CliCommand[int],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """An empty report renders deterministically."""
    monkeypatch.setattr(
        "sys.stdin", io.StringIO(json.dumps({"columns": [], "rows": []}))
    )
    assert run_report_cli(["report"]) == 0
    capsys.readouterr()


def test_report_writes_the_output_file(
    run_report_cli: t.Cli.CliCommand[int],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The rendered report is written to --output-path."""
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload())))
    target = tmp_path / "report.txt"
    assert run_report_cli(["report", "--output-path", str(target)]) == 0
    assert "gc init" in target.read_text(encoding="utf-8")


@pytest.mark.usefixtures("preserve_logging")
def test_report_fails_loud_on_invalid_json(
    run_report_cli: t.Cli.CliCommand[int],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Invalid JSON retains its native cause in one FATAL and exits 1."""
    records: list[p.LoggingRecord] = []
    u.configure_structlog(
        settings=m.StructlogOptions(async_logging=False, observers=(records.append,)),
    )
    source = tmp_path / "report.json"
    source.write_text("{", encoding="utf-8")
    assert run_report_cli(["report", "--input-path", str(source)]) == 1
    assert capsys.readouterr().err.count("report: invalid JSON") == 1
    terminal = [
        record for record in records if record.level == c.LogLevel.CRITICAL.lower()
    ]
    tm.that(len(terminal), eq=1)
    tm.that(terminal[0].exception, is_=c.ValidationError)
    tm.ok(tm.not_none(terminal[0].exception).__traceback__ is not None)
    tm.that(terminal[0].message, has="report: invalid JSON")


@pytest.mark.usefixtures("preserve_logging")
def test_report_fails_loud_on_an_invalid_payload(
    run_report_cli: t.Cli.CliCommand[int],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Missing required columns retain the native validation failure."""
    records: list[p.LoggingRecord] = []
    u.configure_structlog(
        settings=m.StructlogOptions(async_logging=False, observers=(records.append,)),
    )
    source = tmp_path / "report.json"
    source.write_text(json.dumps({"rows": []}), encoding="utf-8")
    assert run_report_cli(["report", "--input-path", str(source)]) == 1
    tm.that(capsys.readouterr().err, has="columns")
    terminal = [
        record for record in records if record.level == c.LogLevel.CRITICAL.lower()
    ]
    tm.that(len(terminal), eq=1)
    tm.that(terminal[0].exception, is_=c.ValidationError)
    tm.ok(tm.not_none(terminal[0].exception).__traceback__ is not None)
    tm.that(terminal[0].message.count("columns"), eq=1)


@pytest.mark.usefixtures("preserve_logging")
def test_report_fails_loud_on_an_unwritable_output(
    run_report_cli: t.Cli.CliCommand[int],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """An unwritable output retains the native I/O failure without effects."""
    records: list[p.LoggingRecord] = []
    u.configure_structlog(
        settings=m.StructlogOptions(async_logging=False, observers=(records.append,)),
    )
    source = tmp_path / "report.json"
    source.write_text(json.dumps(payload()), encoding="utf-8")
    unwritable = str(tmp_path / "missing" / "out.txt")
    assert (
        run_report_cli([
            "report",
            "--input-path",
            str(source),
            "--output-path",
            unwritable,
        ])
        == 1
    )
    tm.that(capsys.readouterr().err, has="missing")
    terminal = [
        record for record in records if record.level == c.LogLevel.CRITICAL.lower()
    ]
    tm.that(len(terminal), eq=1)
    tm.that(terminal[0].exception, is_=FileNotFoundError)
    tm.ok(tm.not_none(terminal[0].exception).__traceback__ is not None)
    tm.that(terminal[0].message.count("missing"), eq=1)
    tm.fail((tmp_path / "missing").exists())


def test_generic_app_does_not_gain_the_report_command() -> None:
    """A consumer app built by the generic helper has no report command."""
    cli = FlextCli()
    app = cli.create_app_with_common_params(name="consumer", help_text="consumer")
    result = cli.execute_app(app, prog_name="consumer", args=["report"])
    assert not result.success
    assert "No such command 'report'" in (result.error or "")


@pytest.mark.parametrize(
    "separator",
    ["\n", "\r", "\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"],
)
@pytest.mark.parametrize("field", ["message", "title", "columns", "rows"])
def test_report_rejects_a_multiline_value(
    run_report_cli: t.Cli.CliCommand[int],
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
    assert run_report_cli(["report", "--input-path", str(source)]) == 1
    assert field in capsys.readouterr().err


@pytest.mark.usefixtures("preserve_logging")
def test_direct_report_command_call_fails_loud(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A direct call emits one FATAL with its cause and exits non-zero."""
    records: list[p.LoggingRecord] = []
    u.configure_structlog(
        settings=m.StructlogOptions(async_logging=False, observers=(records.append,)),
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
    tm.that(len(terminal), eq=1)
    tm.that(terminal[0].exception, is_=c.ValidationError)
    tm.ok(tm.not_none(terminal[0].exception).__traceback__ is not None)
    tm.that(terminal[0].message, has="report: invalid JSON")
