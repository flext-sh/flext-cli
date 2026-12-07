"""Generic data-report helpers shared through ``u.Cli``.

One owner for every CLI domain that needs to present homogeneous tabular data:
the caller builds a typed ``m.Cli.DataReportRequest`` and this facade renders it
with the canonical table engine. No domain re-implements column building or
formatting.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli import c, m, p, r
from flext_cli._utilities import FlextCliUtilitiesTables


class FlextCliUtilitiesReport:
    """Canonical generic data report exposed through ``u.Cli.report_*``."""

    @staticmethod
    def report_render(request: p.Cli.DataReportRequest) -> p.Result[str]:
        """Render one data report as a table, a Markdown table or JSON.

        Returns:
            The resulting ``p.Result[str]``.

        """
        if request.output_format == c.Cli.ReportFormat.JSON:
            return r[str].ok(request.model_dump_json(indent=2))
        table_format = (
            c.Cli.TabularFormat.PIPE
            if request.output_format == c.Cli.ReportFormat.MARKDOWN
            else c.Cli.TabularFormat(request.table_format)
        )
        config = m.Cli.TableConfig(
            headers=tuple(request.columns),
            title=request.title or None,
            show_header=request.show_header,
            table_format=table_format,
        )
        resultado = FlextCliUtilitiesTables.tables_render(tuple(request.rows), config)
        if not request.message:
            return resultado
        return resultado.map(lambda texto: f"{texto}\n\n{request.message}")


__all__: list[str] = ["FlextCliUtilitiesReport"]
