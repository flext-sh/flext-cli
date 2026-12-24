# AUTO-GENERATED FILE — Regenerate with: make check
"""CLI type facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_core import FlextTypes

from flext_cli._typings import (
    FlextCliTypesAtomicFiles,
    FlextCliTypesBase,
    FlextCliTypesDomain,
    FlextCliTypesPipeline,
    FlextCliTypesXlsx,
)


class FlextCliTypes(FlextTypes):
    """CLI type definitions extending flext-core FlextTypes via inheritance."""

    class Cli(
        FlextCliTypesAtomicFiles,
        FlextCliTypesBase,
        FlextCliTypesDomain,
        FlextCliTypesPipeline,
        FlextCliTypesXlsx,
    ):
        """CLI types namespace for cross-project access."""


t = FlextCliTypes

__all__: list[str] = ["FlextCliTypes", "t"]
