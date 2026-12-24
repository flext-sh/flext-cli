# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Utilities. Toml package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._utilities._toml.conversion import FlextCliUtilitiesTomlConversion
    from flext_cli._utilities._toml.documents import FlextCliUtilitiesTomlDocuments
    from flext_cli._utilities._toml.mapping_writes import (
        FlextCliUtilitiesTomlMappingWrites,
    )
    from flext_cli._utilities._toml.paths import FlextCliUtilitiesTomlPaths
    from flext_cli._utilities._toml.string_lists import FlextCliUtilitiesTomlStringLists
    from flext_cli._utilities._toml.sync import FlextCliUtilitiesTomlSync
    from flext_cli._utilities._toml.tables import FlextCliUtilitiesTomlTables


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliUtilitiesTomlConversion": ".conversion",
    "FlextCliUtilitiesTomlDocuments": ".documents",
    "FlextCliUtilitiesTomlMappingWrites": ".mapping_writes",
    "FlextCliUtilitiesTomlPaths": ".paths",
    "FlextCliUtilitiesTomlStringLists": ".string_lists",
    "FlextCliUtilitiesTomlSync": ".sync",
    "FlextCliUtilitiesTomlTables": ".tables",
}
__all__ = (
    "FlextCliUtilitiesTomlConversion",
    "FlextCliUtilitiesTomlDocuments",
    "FlextCliUtilitiesTomlMappingWrites",
    "FlextCliUtilitiesTomlPaths",
    "FlextCliUtilitiesTomlStringLists",
    "FlextCliUtilitiesTomlSync",
    "FlextCliUtilitiesTomlTables",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
