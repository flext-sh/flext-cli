"""CLI table data helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._tables import FlextCliUtilitiesTablesRenderer
from flext_cli._utilities._tables.data import FlextCliUtilitiesTablesData


class FlextCliUtilitiesTables(
    FlextCliUtilitiesTablesData,
    FlextCliUtilitiesTablesRenderer,
):
    """Table helpers exposed through ``u.Cli.tables_*``."""


__all__: list[str] = ["FlextCliUtilitiesTables"]
