# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli.services. Prompts package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli.services._prompts.support import FlextCliServicesPromptsSupport


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliServicesPromptsSupport": ".support",
}
__all__ = ("FlextCliServicesPromptsSupport",)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
