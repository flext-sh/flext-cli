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
from typing import TYPE_CHECKING

import flext_cli
from flext_cli import m

if TYPE_CHECKING:
    from typing import Never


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
    rendered = flext_cli.u.Cli.report_render(parse(payload))
    if not rendered.success:
        raise ValueError(flext_cli.r.require_error(rendered))
    return rendered.value


def _abort(message: str, *, exception: Exception) -> Never:
    """Exit non-zero with one terminal event and the original cause."""
    failure = flext_cli.r[bool].fail(message, exception=exception)
    flext_cli.u.Cli.framework_exit_result(failure)
    flext_cli.u.Cli.commands_emit_result_error(failure)
    flext_cli.u.Cli.framework_exit(flext_cli.c.Cli.EXIT_CODE_FAILURE)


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
    except flext_cli.c.ValidationError as exc:
        if exc.errors()[0]["type"] == "json_invalid":
            _abort(f"report: invalid JSON: {exc}", exception=exc)
        _abort(str(exc), exception=exc)
    except (OSError, ValueError) as exc:
        _abort(str(exc), exception=exc)
    try:
        _emit(text, output_path)
    except OSError as exc:
        _abort(str(exc), exception=exc)
