"""FLEXT CLI - Tabulate Integration Layer.

This module provides lightweight ASCII table formatting as an alternative
to Rich tables. Optimized for performance, plain text output, and large datasets.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import MutableSequence
from typing import TYPE_CHECKING

from flext_cli import c, p, s, u

if TYPE_CHECKING:
    from flext_cli import t


class FlextCliTables(s[p.Cli.RuntimeStatus]):
    """Tabulate integration for lightweight ASCII tables."""

    @staticmethod
    def format_table(
        data: t.Cli.TableDataSource,
        settings: p.Cli.TableConfig | None = None,
        **config_kwargs: t.Cli.TableConfigValue,
    ) -> p.Result[str]:
        """Format table data to a string using the public CLI API.

        Args:
            data: Table source data to format.
            settings: Optional table configuration; defaults apply when omitted.
            config_kwargs: Individual configuration values keyed by name.

        Returns:
            The resulting ``p.Result[str]``.

        """
        return u.Cli.tables_resolve_config(settings, **config_kwargs).flat_map(
            lambda config_final: u.Cli.tables_normalize_data(data).flat_map(
                lambda rows: u.Cli.tables_render(rows, config_final),
            ),
        )

    @classmethod
    def show_table(
        cls,
        data: t.Cli.TableDataSource,
        settings: p.Cli.TableConfig | None = None,
        **config_kwargs: t.Cli.TableConfigValue,
    ) -> None:
        """Render and display a formatted table on the console.

        Args:
            data: Table source data to render.
            settings: Optional table configuration; defaults apply when omitted.
            config_kwargs: Individual configuration values keyed by name.

        """
        config = u.Cli.tables_resolve_config(settings, **config_kwargs)
        outcome = config.flat_map(lambda resolved: cls.format_table(data, resolved))
        if outcome.failure:
            u.Cli.formatters_print(*u.Cli.output_table_error(outcome.error))
        elif title := config.value.title:
            u.Cli.formatters_print(title, style=c.Cli.MessageStyles.BOLD)
        u.Cli.formatters_print(outcome.value if outcome.success else "")


__all__: MutableSequence[str] = ["FlextCliTables"]
