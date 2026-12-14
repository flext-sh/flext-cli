"""Generic data-report helpers shared through ``u.Cli``.

One owner for every CLI domain that needs to present homogeneous tabular data:
the caller builds a typed ``m.Cli.DataReportRequest`` and this facade renders it
with the canonical table engine. No domain re-implements column building or
formatting.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import flext_cli
from flext_cli import _utilities

if TYPE_CHECKING:
    from flext_cli import p


class FlextCliUtilitiesReport:
    """Canonical generic data report exposed through ``u.Cli.report_*``."""

    @staticmethod
    def report_render(request: p.Cli.DataReportRequest) -> p.Result[str]:
        """Render one data report as a deterministic plain-text table.

        The title heads the report, the table follows and the single-line
        verdict message closes it; the output ends with one newline.

        Returns:
            The resulting ``p.Result[str]``.

        """
        config = flext_cli.m.Cli.TableConfig(
            headers=tuple(request.columns),
            title=request.title or None,
            show_header=request.show_header,
            table_format=flext_cli.c.Cli.TabularFormat(request.table_format),
        )
        return (
            (_utilities.FlextCliUtilitiesTables)
            .tables_render(tuple(request.rows), config)
            .map(
                lambda table: (
                    "\n\n".join(
                        part for part in (request.title, table, request.message) if part
                    )
                    + "\n"
                )
            )
        )


__all__: list[str] = ["FlextCliUtilitiesReport"]
