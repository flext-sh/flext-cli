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

from flext_cli import c, m, r, u


class FlextCliReport:
    """Bind the report renderer to command streams and files."""

    @staticmethod
    def _render(input_path: str) -> str:
        """Read and validate the request at the input boundary.

        Returns:
            The rendered table.

        Raises:
            ValueError: The payload or table is invalid.

        """
        raw = (
            sys.stdin.read()
            if input_path == c.Cli.STANDARD_STREAM
            else u.Cli.files_read_text(input_path).unwrap()
        )
        rendered = u.Cli.report_render(m.Cli.DataReportRequest.model_validate_json(raw))
        if not rendered.success:
            raise ValueError(r.require_error(rendered))
        return rendered.value

    @classmethod
    def report_command(
        cls,
        input_path: str = c.Cli.STANDARD_STREAM,
        output_path: str = c.Cli.STANDARD_STREAM,
    ) -> None:
        """Render JSON once and preserve the original failure at the CLI boundary."""
        try:
            text = cls._render(input_path)
            if output_path == c.Cli.STANDARD_STREAM:
                sys.stdout.write(text)
            else:
                u.Cli.files_write_text(output_path, text).unwrap()
        except (OSError, ValueError) as exc:
            message = (
                c.Cli.ERR_REPORT_JSON.format(error=exc)
                if isinstance(exc, c.ValidationError)
                and exc.errors()[0]["type"] == c.Cli.JSON_INVALID
                else str(exc)
            )
            failure = r[bool].fail(message, exception=exc)
            u.Cli.framework_exit_result(failure)
            u.Cli.commands_emit_result_error(failure)
            u.Cli.framework_exit(c.Cli.EXIT_CODE_FAILURE)


report_command = FlextCliReport.report_command

__all__ = ["report_command"]
