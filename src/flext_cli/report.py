"""Unified report command for flext-cli.

The payload is the project's generic data-report model
(``m.Cli.DataReportRequest``): ordered columns, rows, an optional title and a
trailing verdict line. Rendering is owned by ``u.Cli.report_render`` — the
canonical table engine — so this command adds no second schema and no second
renderer.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Never

from flext_cli import c, m, r, u


def parse(payload: object) -> m.Cli.DataReportRequest:
    """Validate a report payload into the project's data-report model.

    Returns:
        The resulting ``m.Cli.DataReportRequest``.

    """
    return m.Cli.DataReportRequest.model_validate(payload)


def render(payload: object) -> str:
    """Render one report payload as the canonical plain-text table.

    A payload that fails validation or table rendering raises ``ValueError``.

    Returns:
        The resulting ``str``.

    Raises:
        ValueError: If ``not rendered.success``.

    """
    request = parse(payload)
    rendered = u.Cli.report_render(request)
    if not rendered.success:
        raise ValueError(r.require_error(rendered))
    text = rendered.value
    if request.message:
        text = f"{text}\n\n{request.message}"
    return text


def _abort(message: str) -> Never:
    """Exit non-zero, rendering the failure once on every invocation path."""
    failure = r[bool].fail(message)
    u.Cli.framework_exit_result(failure)
    u.Cli.commands_emit_result_error(failure)
    u.Cli.framework_exit(c.Cli.EXIT_CODE_FAILURE)


def _load_payload(input_path: str) -> object:
    if input_path == "-":
        return json.loads(sys.stdin.read())
    return json.loads(Path(input_path).read_text(encoding="utf-8"))


def _emit(text: str, output_path: str) -> None:
    if output_path == "-":
        sys.stdout.write(text)
    else:
        Path(output_path).write_text(text, encoding="utf-8")


def report_command(input_path: str = "-", output_path: str = "-") -> None:
    """Render a unified data report from a JSON file (``-`` reads stdin).

    Every failure is rendered once and exits non-zero, inside the CLI and on a
    direct invocation alike.

    """
    try:
        text = render(_load_payload(input_path))
    except json.JSONDecodeError as exc:
        _abort(f"report: invalid JSON: {exc}")
    except (OSError, ValueError) as exc:
        _abort(str(exc))
    try:
        _emit(text, output_path)
    except OSError as exc:
        _abort(str(exc))
