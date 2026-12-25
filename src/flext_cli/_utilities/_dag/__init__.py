# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Utilities. Dag package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._utilities._dag.graph import FlextCliUtilitiesDagGraph
    from flext_cli._utilities._dag.model import FlextCliUtilitiesDagModel
    from flext_cli._utilities._dag.waves import FlextCliUtilitiesDagWaves


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliUtilitiesDagGraph": ".graph",
    "FlextCliUtilitiesDagModel": ".model",
    "FlextCliUtilitiesDagWaves": ".waves",
}
__all__ = (
    "FlextCliUtilitiesDagGraph",
    "FlextCliUtilitiesDagModel",
    "FlextCliUtilitiesDagWaves",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
