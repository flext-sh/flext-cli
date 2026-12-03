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

from flext_cli import m, r, u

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
        # A blockquote keeps a summary that starts with '#' or '-' a paragraph,
        # not a heading or a list item that could forge a verdict marker.
        lines += ["", f"> {report.summary}"]
    for section in report.sections:
        lines += ["", f"## {section.name}"]
        for item in section.items:
            evidence = f" — {item.evidence}" if item.evidence else ""
            lines.append(f"- [{_MARKERS[item.status]}] {item.item}{evidence}")
    return "\n".join(lines) + "\n"


def render(payload: object, output_format: str) -> str:
    """Render one payload as ``markdown`` or ``json``.

    Args:
        payload: JSON-shaped report data.
        output_format: ``markdown`` or ``json``.

    Returns:
        The rendered text.

    Raises:
        ValueError: The payload fails validation, or ``output_format`` is not
            ``markdown`` or ``json``.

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


def _abort(message: str) -> None:
    """Route one command failure through the framework's single render."""
    u.Cli.framework_exit_result(r[bool].fail(message))


def report_command(
    input_path: str = "-",
    output_format: str = "markdown",
    output_path: str = "-",
) -> None:
    """Render a unified report from a JSON file (``-`` reads stdin).

    Inside the CLI the framework renders a failure once and exits non-zero; a
    direct invocation reports the failure through the framework result instead
    of raising.

    """
    try:
        text = render(_load_payload(input_path), output_format)
    except json.JSONDecodeError as exc:
        _abort(f"report: invalid JSON: {exc}")
        return
    except (OSError, ValueError) as exc:
        _abort(str(exc))
        return
    try:
        _emit(text, output_path)
    except OSError as exc:
        _abort(str(exc))
