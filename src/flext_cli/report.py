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

from flext_cli import m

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
        ValueError: If report.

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


def report_command(
    input_path: str = "-",
    output_format: str = "markdown",
    output_path: str = "-",
) -> int:
    """Render a unified report from a JSON file (``-`` reads stdin).

    Returns:
        0 on success, 1 on any validation, read or write failure, so a failed
        report is a failed command rather than an empty success.

    """
    try:
        text = render(_load_payload(input_path), output_format)
    except json.JSONDecodeError as exc:
        sys.stderr.write(f"report: invalid JSON: {exc}\n")
        return 1
    except (OSError, ValueError) as exc:
        sys.stderr.write(f"{exc}\n")
        return 1
    try:
        _emit(text, output_path)
    except OSError as exc:
        sys.stderr.write(f"{exc}\n")
        return 1
    return 0
