"""Unified report rendering for flext-cli.

A report is the one document every FLEXT tool can emit about a run: a title, a
verdict, the sections of measured items and the evidence behind each. This
module renders that document as Markdown or JSON from a JSON payload, so a
report is data a caller owns rather than prose a caller hand-writes.

The payload shape is small and validated on read:

    {
      "title": "…",
      "status": "ok" | "warn" | "fail",
      "summary": "…",
      "sections": [
        {"name": "…", "items": [
          {"item": "…", "status": "ok" | "warn" | "fail" | "info",
           "evidence": "…"}
        ]}
      ]
    }

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

_MARKERS = {"ok": "OK", "warn": "WARN", "fail": "FAIL", "info": "INFO"}
_ITEM_VERDICTS = frozenset({"ok", "warn", "fail", "info"})
_REPORT_VERDICTS = frozenset({"ok", "warn", "fail"})


@dataclass(frozen=True, slots=True)
class ReportItem:
    """One measured item and the evidence behind it."""

    item: str
    status: str
    evidence: str


@dataclass(frozen=True, slots=True)
class ReportSection:
    """One named group of measured items."""

    name: str
    items: tuple[ReportItem, ...]


@dataclass(frozen=True, slots=True)
class Report:
    """A validated report ready to render."""

    title: str
    status: str
    summary: str
    sections: tuple[ReportSection, ...]


def _fail(message: str) -> ValueError:
    return ValueError(f"report: {message}")


def _object(value: object, field: str) -> dict[str, object]:
    if not isinstance(value, dict):
        msg = f"{field} must be a JSON object"
        raise _fail(msg)
    return value


def _items(value: object, field: str) -> list[object]:
    if not isinstance(value, list):
        msg = f"{field} must be a list"
        raise _fail(msg)
    return value


def _text(value: object, field: str, *, required: bool) -> str:
    if value is None and not required:
        return ""
    if not isinstance(value, str) or (required and not value.strip()):
        msg = f"{field} must be a non-empty string"
        raise _fail(msg)
    if "\n" in value or "\r" in value:
        msg = f"{field} must be a single line"
        raise _fail(msg)
    return value.strip()


def _verdict(value: object, field: str, allowed: frozenset[str]) -> str:
    if not isinstance(value, str) or value.lower() not in allowed:
        msg = f"{field} must be one of {sorted(allowed)}, got {value!r}"
        raise _fail(msg)
    return value.lower()


def _item(value: object, field: str) -> ReportItem:
    raw = _object(value, field)
    return ReportItem(
        item=_text(raw.get("item"), f"{field}.item", required=True),
        status=_verdict(raw.get("status"), f"{field}.status", _ITEM_VERDICTS),
        evidence=_text(raw.get("evidence"), f"{field}.evidence", required=False),
    )


def _section(value: object, field: str) -> ReportSection:
    raw = _object(value, field)
    entries = _items(raw.get("items", []), f"{field}.items")
    return ReportSection(
        name=_text(raw.get("name"), f"{field}.name", required=True),
        items=tuple(
            _item(entry, f"{field}.items[{index}]")
            for index, entry in enumerate(entries)
        ),
    )


def parse(payload: object) -> Report:
    """Validate a report payload and return its typed form.

    Returns:
        The resulting ``Report``.

    """
    raw = _object(payload, "payload")
    return Report(
        title=_text(raw.get("title"), "title", required=True),
        status=_verdict(raw.get("status"), "status", _REPORT_VERDICTS),
        summary=_text(raw.get("summary"), "summary", required=False),
        sections=tuple(
            _section(entry, f"sections[{index}]")
            for index, entry in enumerate(_items(raw.get("sections", []), "sections"))
        ),
    )


def render_markdown(report: Report) -> str:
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
        _fail: If unsupported format.

    """
    report = parse(payload)
    if output_format == "json":
        return json.dumps(_as_payload(report), indent=2, ensure_ascii=False) + "\n"
    if output_format == "markdown":
        return render_markdown(report)
    msg = f"unsupported format {output_format!r}; use markdown or json"
    raise _fail(msg)


def _as_payload(report: Report) -> dict[str, object]:
    return {
        "title": report.title,
        "status": report.status,
        "summary": report.summary,
        "sections": [
            {
                "name": section.name,
                "items": [
                    {
                        "item": item.item,
                        "status": item.status,
                        "evidence": item.evidence,
                    }
                    for item in section.items
                ],
            }
            for section in report.sections
        ],
    }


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
