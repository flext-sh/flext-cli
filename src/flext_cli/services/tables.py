"""FLEXT CLI - Tabulate Integration Layer.

This module provides lightweight ASCII table formatting as an alternative
to Rich tables. Optimized for performance, plain text output, and large datasets.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import MutableSequence
from typing import TYPE_CHECKING

import flext_cli
from flext_cli import p, s, services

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
        return flext_cli.u.Cli.tables_resolve_config(
            settings, **config_kwargs
        ).flat_map(
            lambda config_final: flext_cli.u.Cli.tables_normalize_data(data).flat_map(
                lambda rows: flext_cli.u.Cli.tables_render(rows, config_final),
            ),
        )

    @staticmethod
    def show_table(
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

        def _render_with_title(rendered: str, title: str | None = None) -> str:
            if title:
                services.FlextCliFormatters.print(
                    title, style=flext_cli.c.Cli.MessageStyles.BOLD
                )
            return rendered

        def _print_error(error: str | None) -> str:
            error_line, error_style = flext_cli.u.Cli.output_table_error(error)
            services.FlextCliFormatters.print(error_line, style=error_style)
            return ""

        outcome = flext_cli.u.Cli.tables_resolve_config(
            settings, **config_kwargs
        ).flat_map(
            lambda config_final: flext_cli.u.Cli.tables_normalize_data(data).flat_map(
                lambda rows: flext_cli.u.Cli.tables_render(rows, config_final).map(
                    lambda rendered: _render_with_title(rendered, config_final.title),
                ),
            ),
        )
        services.FlextCliFormatters.print(
            outcome.fold(on_success=lambda value: value, on_failure=_print_error),
        )


__all__: MutableSequence[str] = ["FlextCliTables"]
