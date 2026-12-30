# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Protocols. Services package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._protocols._services.base import (
        FlextCliProtocolsServicesBaseProcessHandle,
    )
    from flext_cli._protocols._services.process import FlextCliProtocolsServicesProcess


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliProtocolsServicesBaseProcessHandle": ".base",
    "FlextCliProtocolsServicesProcess": ".process",
}
__all__ = (
    "FlextCliProtocolsServicesBaseProcessHandle",
    "FlextCliProtocolsServicesProcess",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
