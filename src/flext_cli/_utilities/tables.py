# AUTO-GENERATED FILE — Regenerate with: make check
"""Compose CLI table operations.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

    from flext_cli import p, t


class _FlextCliUtilitiesTablesRenderer:
    """Calls to ``FlextCliUtilitiesTablesRenderer``."""

    @staticmethod
    def tables_normalize_data(
        data: t.Cli.TableDataSource,
    ) -> p.Result[Sequence[t.Cli.TableRow]]:
        """Validate and normalize mapping/sequence inputs to tabulate rows.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._tables import FlextCliUtilitiesTablesRenderer

        part = FlextCliUtilitiesTablesRenderer
        return part.tables_normalize_data(data)

    @staticmethod
    def tables_render(
        rows: Sequence[t.Cli.TableRow],
        settings: p.Cli.TableConfig,
    ) -> p.Result[str]:
        """Render normalized rows to a plain-text table string.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._tables import FlextCliUtilitiesTablesRenderer

        part = FlextCliUtilitiesTablesRenderer
        return part.tables_render(rows, settings)

    @staticmethod
    def tables_resolve_config(
        settings: p.Cli.TableConfig | None = None,
        **settings_kwargs: t.Cli.TableConfigValue,
    ) -> p.Result[p.Cli.TableConfig]:
        """Resolve table config via canonical Pydantic model contract.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._tables import FlextCliUtilitiesTablesRenderer

        part = FlextCliUtilitiesTablesRenderer
        return part.tables_resolve_config(settings, **settings_kwargs)


class FlextCliUtilitiesTables(_FlextCliUtilitiesTablesRenderer):
    """Expose the table domain operations."""


__all__: list[str] = ["FlextCliUtilitiesTables"]
