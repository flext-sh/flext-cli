"""Generic TOML helpers shared through ``u.Cli.toml_*``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._toml import (
    FlextCliUtilitiesTomlConversion,
    FlextCliUtilitiesTomlDocuments,
    FlextCliUtilitiesTomlMappingWrites,
    FlextCliUtilitiesTomlPaths,
    FlextCliUtilitiesTomlStringLists,
    FlextCliUtilitiesTomlSync,
    FlextCliUtilitiesTomlTables,
)


class FlextCliUtilitiesToml(
    FlextCliUtilitiesTomlConversion,
    FlextCliUtilitiesTomlTables,
    FlextCliUtilitiesTomlPaths,
    FlextCliUtilitiesTomlSync,
    FlextCliUtilitiesTomlStringLists,
    FlextCliUtilitiesTomlDocuments,
    FlextCliUtilitiesTomlMappingWrites,
):
    """Public facade for FlextCliUtilitiesToml."""


__all__: list[str] = ["FlextCliUtilitiesToml"]
