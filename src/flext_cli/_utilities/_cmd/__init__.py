# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Utilities. Cmd package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._utilities._cmd.status import FlextCliUtilitiesCmdStatus


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliUtilitiesCmdStatus": ".status",
}
__all__ = ("FlextCliUtilitiesCmdStatus",)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
