"""Unified report command for flext-cli.

The payload is the one data-report schema, ``m.Cli.DataReportRequest``
(columns, rows, optional title and trailing verdict line), validated once at
this boundary. ``u.Cli.report_render`` is the one renderer and owns the table,
Markdown and JSON formats.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from flext_cli import c, m, r, u


def _abort(message: str) -> None:
    """Route one command failure through the framework's single render."""
    u.Cli.framework_exit_result(r[bool].fail(message))


def report_command(
    input_path: str = "-",
    output_format: str = c.Cli.ReportFormat.TABLE,
    output_path: str = "-",
) -> None:
    """Render a unified data report from a JSON file (``-`` reads stdin).

    Inside the CLI the framework renders a failure once and exits non-zero.

    """
    try:
        raw = (
            sys.stdin.read()
            if input_path == "-"
            else Path(input_path).read_text(encoding="utf-8")
        )
        request = m.Cli.DataReportRequest.model_validate(json.loads(raw))
        rendered = u.Cli.report_render(
            request.model_copy(
                update={"output_format": c.Cli.ReportFormat(output_format)}
            )
        )
    except json.JSONDecodeError as exc:
        _abort(f"report: invalid JSON: {exc}")
        return
    except (OSError, ValueError) as exc:
        _abort(f"report: {exc}")
        return
    if not rendered.success:
        _abort(f"report: {r.require_error(rendered)}")
        return
    try:
        if output_path == "-":
            sys.stdout.write(rendered.value + "\n")
        else:
            Path(output_path).write_text(rendered.value + "\n", encoding="utf-8")
    except OSError as exc:
        _abort(f"report: {exc}")
