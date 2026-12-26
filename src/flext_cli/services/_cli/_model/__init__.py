# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli.services. Cli. Model package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli.services._cli._model.commands import FlextCliCliModelCommands
    from flext_cli.services._cli._model.options import FlextCliCliModelOptions


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliCliModelCommands": ".commands",
    "FlextCliCliModelOptions": ".options",
}
__all__ = ("FlextCliCliModelCommands", "FlextCliCliModelOptions")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
