# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Utilities. Framework package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._utilities._framework.application import (
        FlextCliUtilitiesFrameworkApplication,
    )
    from flext_cli._utilities._framework.execution import (
        FlextCliUtilitiesFrameworkExecution,
    )
    from flext_cli._utilities._framework.parameters import (
        FlextCliUtilitiesFrameworkParameters,
    )
    from flext_cli._utilities._framework.registration import (
        FlextCliUtilitiesFrameworkRegistration,
    )
    from flext_cli._utilities._framework.routes import FlextCliUtilitiesFrameworkRoutes


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliUtilitiesFrameworkApplication": ".application",
    "FlextCliUtilitiesFrameworkExecution": ".execution",
    "FlextCliUtilitiesFrameworkParameters": ".parameters",
    "FlextCliUtilitiesFrameworkRegistration": ".registration",
    "FlextCliUtilitiesFrameworkRoutes": ".routes",
}
__all__ = (
    "FlextCliUtilitiesFrameworkApplication",
    "FlextCliUtilitiesFrameworkExecution",
    "FlextCliUtilitiesFrameworkParameters",
    "FlextCliUtilitiesFrameworkRegistration",
    "FlextCliUtilitiesFrameworkRoutes",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
