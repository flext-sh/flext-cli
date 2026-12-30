# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Typings package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._typings.atomic_files import FlextCliTypesAtomicFiles
    from flext_cli._typings.base import FlextCliTypesBase
    from flext_cli._typings.domain import FlextCliTypesDomain
    from flext_cli._typings.pipeline import FlextCliTypesPipeline
    from flext_cli._typings.xlsx import FlextCliTypesXlsx


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliTypesAtomicFiles": ".atomic_files",
    "FlextCliTypesBase": ".base",
    "FlextCliTypesDomain": ".domain",
    "FlextCliTypesPipeline": ".pipeline",
    "FlextCliTypesXlsx": ".xlsx",
}
__all__ = (
    "FlextCliTypesAtomicFiles",
    "FlextCliTypesBase",
    "FlextCliTypesDomain",
    "FlextCliTypesPipeline",
    "FlextCliTypesXlsx",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
