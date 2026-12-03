"""Unified report rendering for flext-cli.

A report is JSON data a caller owns: title, verdict, sections of measured
items and the evidence behind each. The payload is validated once into the
Pydantic models (``m.Cli.Report*``), which own every field rule; the renderer
reuses those objects and never re-checks a field.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from flext_cli import m, p, r

_MARKERS = {"ok": "OK", "warn": "WARN", "fail": "FAIL", "info": "INFO"}


def parse(payload: object) -> m.Cli.Report:
    """Validate a report payload into its model.

    Returns:
        The resulting ``m.Cli.Report``.

    """
    return m.Cli.Report.model_validate(payload)


def render_markdown(report: m.Cli.Report) -> str:
    """Render a validated report as Markdown.

    Returns:
        The resulting ``str``.

    """
    lines = [f"# {report.title}", "", f"Status: {_MARKERS[report.status]}"]
    if report.summary:
        lines += ["", report.summary]
    for section in report.sections:
        lines += ["", f"## {section.name}"]
        for item in section.items:
            evidence = f" — {item.evidence}" if item.evidence else ""
            lines.append(f"- [{_MARKERS[item.status]}] {item.item}{evidence}")
    return "\n".join(lines) + "\n"


def render(payload: object, output_format: str) -> str:
    """Render one payload as ``markdown`` or ``json``.

    Returns:
        The resulting ``str``.

    Raises:
        ValueError: If the payload is invalid or the format is unsupported.

    """
    report = parse(payload)
    if output_format == "markdown":
        return render_markdown(report)
    if output_format == "json":
        return report.model_dump_json(indent=2) + "\n"
    msg = f"report: unsupported format {output_format!r}; use markdown or json"
    raise ValueError(msg)


def _load_payload(input_path: str) -> object:
    if input_path == "-":
        return json.loads(sys.stdin.read())
    return json.loads(Path(input_path).read_text(encoding="utf-8"))


def _emit(text: str, output_path: str) -> None:
    if output_path == "-":
        sys.stdout.write(text)
    else:
        Path(output_path).write_text(text, encoding="utf-8")


def report_command(request: m.Cli.ReportRequest) -> p.Result[str]:
    """Render a unified report from a JSON payload.

    Returns:
        Success with no extra text (the report went to the requested output),
        or the domain failure the CLI boundary renders once.

    """
    try:
        payload = _load_payload(request.input_path)
        text = render(payload, request.output_format)
        _emit(text, request.output_path)
    except json.JSONDecodeError as exc:
        return r[str].fail(f"report: invalid JSON: {exc}", exception=exc)
    except (OSError, ValueError) as exc:
        return r[str].fail(str(exc), exception=exc)
    return r[str].ok("")


__all__: tuple[str, ...] = (
    "parse",
    "render",
    "render_markdown",
    "report_command",
)
