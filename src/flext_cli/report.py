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


def _abort(message: str, *, exception: Exception) -> Never:
    """Exit non-zero with one terminal event and the original cause."""
    failure = r[bool].fail(message, exception=exception)
    u.Cli.framework_exit_result(failure)
    u.Cli.commands_emit_result_error(failure)
    u.Cli.framework_exit(c.Cli.EXIT_CODE_FAILURE)


def _load_payload(input_path: str) -> object:
    raw = (
        sys.stdin.read()
        if input_path == "-"
        else Path(input_path).read_text(encoding="utf-8")
    )
    return m.Cli.DataReportRequest.model_validate_json(raw)


def _emit(text: str, output_path: str) -> None:
    if output_path == "-":
        sys.stdout.write(text)
    else:
        Path(output_path).write_text(text, encoding="utf-8")


def report_command(input_path: str = "-", output_path: str = "-") -> None:
    """Render a unified data report from a JSON file (``-`` reads stdin).

    Every failure retains its original cause and emits one terminal event,
    inside the CLI and on a direct invocation alike.

    """
    try:
        text = render(_load_payload(input_path))
    except c.ValidationError as exc:
        if exc.errors()[0]["type"] == "json_invalid":
            _abort(f"report: invalid JSON: {exc}", exception=exc)
        _abort(str(exc), exception=exc)
    except (OSError, ValueError) as exc:
        _abort(str(exc), exception=exc)
    try:
        _emit(text, output_path)
    except OSError as exc:
        _abort(str(exc), exception=exc)
