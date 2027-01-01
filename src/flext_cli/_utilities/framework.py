"""Compose the Click and Typer operations behind the CLI facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._framework import (
    FlextCliUtilitiesFrameworkExecution,
    FlextCliUtilitiesFrameworkParameters,
    FlextCliUtilitiesFrameworkRegistration,
)


class FlextCliUtilitiesFramework(
    FlextCliUtilitiesFrameworkExecution,
    FlextCliUtilitiesFrameworkParameters,
    FlextCliUtilitiesFrameworkRegistration,
):
    """Run CLI operations through the private framework adapter."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesFramework",)
