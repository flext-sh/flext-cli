"""CLI Pydantic domain models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Annotated

from flext_core import m

from flext_cli import c, t


class FlextCliModelsBaseTableConfig:
    """Table display configuration models."""

    class TableConfig(m.Value):
        """Table display configuration extending Value via inheritance.

        Fields map directly to the table renderer parameters.
        Inherits frozen=True and extra="forbid" from m.Value.
        """

        # Headers configuration
        headers: Annotated[
            t.Cli.TableHeaders,
            m.Field(
                description=(
                    "Table headers (string like 'keys', 'firstrow' "
                    "or sequence of header names)"
                ),
            ),
        ] = "keys"
        title: Annotated[
            str | None,
            m.Field(description="Optional title printed before the rendered table"),
        ] = None
        show_header: Annotated[
            bool,
            m.Field(description="Whether to show table header"),
        ] = True

        # Format configuration
        table_format: Annotated[
            c.Cli.TabularFormat,
            m.Field(description="Table format enum-derived literal authority"),
        ] = c.Cli.TabularFormat.SIMPLE

        @m.computed_field
        @property
        def table_backend_format(self) -> c.Cli.TabularFormat:
            """Canonical backend format used by table rendering."""
            return (
                c.Cli.TabularFormat.SIMPLE
                if self.table_format == c.Cli.TabularFormat.TABLE
                else self.table_format
            )

        # Number formatting
        floatfmt: Annotated[str, m.Field(description="Float format string")] = ".4g"
        numalign: Annotated[
            str,
            m.Field(description="Number alignment (right, center, left, decimal)"),
        ] = "decimal"

        # String formatting
        stralign: Annotated[
            str,
            m.Field(description="String alignment (left, center, right)"),
        ] = "left"

        align: Annotated[
            str,
            m.Field(description="General alignment (left, center, right, decimal)"),
        ] = "left"

        # Missing values
        missingval: Annotated[
            str,
            m.Field(description="String to use for missing values"),
        ] = ""

        # Index display
        showindex: t.Cli.TableShowIndex = m.Field(
            default=False,
            validate_default=True,
            description="Whether to show row indices",
        )

        # Column alignment
        colalign: Annotated[
            t.Cli.TableColAlign,
            m.Field(description="Per-column alignment (left, center, right, decimal)"),
        ] = None

        # Number parsing
        disable_numparse: t.Cli.TableDisableNumparse = m.Field(
            default=False,
            validate_default=True,
            description="Disable number parsing (bool or list of column indices)",
        )

    class TableRenderRequest(m.Value):
        """Validated table-rendering request for the formatter boundary."""

        columns: Annotated[
            Sequence[str],
            m.Field(description="Ordered table column labels"),
        ]
        rows: Annotated[
            Sequence[Sequence[str]],
            m.Field(description="Ordered table row values"),
        ]
        title: Annotated[str, m.Field(description="Optional table title")] = ""

    class DataReportRequest(m.Value):
        """Validated generic data-report payload shared by every CLI domain."""

        columns: Annotated[
            Sequence[Annotated[str, m.Field(pattern=c.Cli.SINGLE_LINE_PATTERN)]],
            m.Field(description="Ordered report column labels, one line each"),
        ]
        rows: Annotated[
            Sequence[
                Sequence[Annotated[str, m.Field(pattern=c.Cli.SINGLE_LINE_PATTERN)]]
            ],
            m.Field(description="Ordered report row values, one line each"),
        ]
        title: Annotated[
            str,
            m.Field(
                description="Optional report title, one line",
                pattern=c.Cli.SINGLE_LINE_PATTERN,
            ),
        ] = ""
        message: Annotated[
            str,
            m.Field(
                description="Trailing verdict line emitted after the table",
                pattern=c.Cli.SINGLE_LINE_PATTERN,
            ),
        ] = ""
        table_format: Annotated[
            c.Cli.TabularFormat,
            m.Field(description="Table rendering format for the data report"),
        ] = c.Cli.TabularFormat.SIMPLE
        show_header: Annotated[
            bool,
            m.Field(description="Whether to render the header row"),
        ] = True


__all__: list[str] = ["FlextCliModelsBaseTableConfig"]
