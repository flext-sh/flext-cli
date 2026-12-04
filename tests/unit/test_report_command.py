"""Behavior tests for the unified report renderer.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

from flext_cli import api, m
from flext_cli.cli import main
from flext_cli.report import parse, render, report_command


def payload(**values: object) -> dict[str, object]:
    """Return one report payload, with the requested overrides."""
    return {
        "title": values.pop("title", "run"),
        "status": values.pop("status", "warn"),
        "summary": values.pop("summary", "one section"),
        "sections": [
            {
                "name": values.pop("name", "runtime"),
                "items": [
                    {
                        "item": values.pop("item", "gc init"),
                        "status": values.pop("item_status", "ok"),
                        "evidence": values.pop("evidence", "exit 0"),
                    }
                ],
            }
        ],
    }


def request(**values: object) -> m.Cli.ReportRequest:
    """Build a report command request over the defaults.

    Returns:
        The resulting ``m.Cli.ReportRequest``.

    """
    return m.Cli.ReportRequest.model_validate(values)


def test_render_markdown_carries_heading_verdicts_and_evidence() -> None:
    """Test render markdown carries heading verdicts and evidence."""
    text = render(payload(), "markdown")
    assert text.startswith("# run\n")
    assert "Status: WARN" in text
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


def test_render_rejects_an_unknown_format() -> None:
    """Test render rejects an unknown format."""
    with pytest.raises(ValueError, match="unsupported format"):
        render(payload(), "yaml")


def test_parse_recovers_the_previous_input_normalization() -> None:
    """Veredito em maiúsculas desce; texto opcional nulo vira vazio."""
    report = parse(
        payload(
            title=" run ",
            status=" WARN ",
            summary=None,
            name="  runtime  ",
            item=" gc init ",
            item_status=" OK ",
            evidence=None,
        )
    )
    assert report.title == "run"
    assert report.status == "warn"
    assert not report.summary
    assert report.sections[0].name == "runtime"
    assert report.sections[0].items[0].item == "gc init"
    assert report.sections[0].items[0].status == "ok"
    assert not report.sections[0].items[0].evidence


@pytest.mark.parametrize(
    "separador",
    ["\u2028", "\u2029", "\x85", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e"],
)
@pytest.mark.parametrize("field", ["title", "summary", "item", "name", "evidence"])
def test_parse_rejects_every_unicode_separator(field: str, separador: str) -> None:
    """Nenhum separador que ``splitlines`` reconhece pode dividir o documento."""
    with pytest.raises(ValueError, match="String should match pattern"):
        parse(payload(**{field: f"a{separador}b"}))


@pytest.mark.parametrize("resumo", ["```", "~~~", "---", "***"])
def test_parse_rejects_fenced_code_and_thematic_break_summary(
    resumo: str,
) -> None:
    """Cerca de código e quebra temática também abrem bloco Markdown."""
    with pytest.raises(ValueError, match="Markdown block marker"):
        parse(payload(summary=resumo))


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


def test_parse_rejects_an_invalid_verdict() -> None:
    """Um veredito fora do Literal falha alto, não vira texto livre."""
    data = payload()
    data["status"] = "okay"
    with pytest.raises(ValueError, match="Input should be"):
        parse(data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "run\n# injected"),
        ("summary", "one\rStatus: OK"),
        ("title", "run\u2028# injected"),
    ],
)
def test_parse_rejects_multiline_single_line_fields(field: str, value: str) -> None:
    """Test parse rejects multiline single line fields."""
    data = payload()
    data[field] = value
    with pytest.raises(ValueError, match="String should match pattern"):
        parse(data)


@pytest.mark.parametrize("field", ["item", "name"])
def test_parse_rejects_multiline_item_and_section_fields(field: str) -> None:
    """Item e nome de seção não podem abrir heading ou lista."""
    data = (
        payload(item="gc init\n- [OK] fake")
        if field == "item"
        else payload(name="runtime\n## injected")
    )
    with pytest.raises(ValueError, match="String should match pattern"):
        parse(data)


def test_parse_rejects_a_summary_that_opens_a_markdown_block() -> None:
    """Um resumo de uma linha não pode mudar a estrutura do documento."""
    data = payload()
    data["summary"] = "## Overall"
    with pytest.raises(ValueError, match="Markdown block marker"):
        parse(data)


@pytest.mark.parametrize("field", ["title", "item", "name"])
def test_parse_rejects_blank_required_text(field: str) -> None:
    """Texto obrigatório só com espaço não deixa heading vazio."""
    data = (
        payload(title="   ")
        if field == "title"
        else payload(item="   ")
        if field == "item"
        else payload(name="   ")
    )
    with pytest.raises(ValueError, match="must not be blank"):
        parse(data)


def test_report_command_renders_a_file_and_writes_the_output(tmp_path: Path) -> None:
    """Test report command renders a file and writes the output."""
    source = tmp_path / "report.json"
    source.write_text(json.dumps(payload()), encoding="utf-8")
    target = tmp_path / "report.md"
    result = report_command(request(input_path=str(source), output_path=str(target)))
    assert result.success
    assert target.read_text(encoding="utf-8").startswith("# run\n")


def test_report_command_reads_stdin_and_writes_stdout(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Test report command reads stdin and writes stdout."""
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload())))
    result = report_command(request(input_path="-", output_format="json"))
    assert result.success
    assert json.loads(capsys.readouterr().out)["title"] == "run"


def test_report_command_fails_on_invalid_json(tmp_path: Path) -> None:
    """JSON inválido vira falha de domínio, sem escrever no stderr aqui."""
    source = tmp_path / "report.json"
    source.write_text("{", encoding="utf-8")
    result = report_command(request(input_path=str(source)))
    assert result.failure
    assert "invalid JSON" in (result.error or "")


def test_report_command_fails_on_an_unwritable_output(tmp_path: Path) -> None:
    """Falha de escrita é falha de domínio do CLI."""
    source = tmp_path / "report.json"
    source.write_text(json.dumps(payload()), encoding="utf-8")
    unwritable = str(tmp_path / "missing" / "out.md")
    result = report_command(request(input_path=str(source), output_path=unwritable))
    assert result.failure


def test_cli_prints_the_failure_once_without_stdout(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """O boundary do CLI imprime o diagnóstico uma vez, no stderr."""
    source = tmp_path / "report.json"
    source.write_text("{", encoding="utf-8")
    code = main(["report", "--input-path", str(source)])
    captured = capsys.readouterr()
    assert code != 0
    assert not captured.out
    assert captured.err.count("invalid JSON") == 1


def test_cli_rejects_an_unknown_format_as_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Formato fora do Literal é erro de uso, impresso uma vez."""
    source = tmp_path / "report.json"
    source.write_text(json.dumps(payload()), encoding="utf-8")
    code = main(["report", "--input-path", str(source), "--output-format", "yaml"])
    captured = capsys.readouterr()
    assert code != 0
    assert not captured.out
    assert captured.err.strip()


def test_cli_prints_the_write_failure_once(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Saída não gravável: diagnóstico no stderr, nada no stdout."""
    source = tmp_path / "report.json"
    source.write_text(json.dumps(payload()), encoding="utf-8")
    unwritable = str(tmp_path / "missing" / "out.md")
    code = main(["report", "--input-path", str(source), "--output-path", unwritable])
    captured = capsys.readouterr()
    assert code != 0
    assert not captured.out
    assert captured.err.strip()


def test_root_exposes_report_and_consumer_apps_do_not(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """``report`` é do flext-cli raiz; um app consumidor não o herda."""
    assert main(["--help"]) == 0
    assert "report" in capsys.readouterr().out
    consumer = api.cli.create_app_with_common_params(
        name="consumer",
        help_text="consumer application",
    )
    api.cli.execute_app(consumer, prog_name="consumer", args=["--help"])
    assert "report" not in capsys.readouterr().out
