"""Process facade of ``u.Cli``: finished runs and managed children.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._runtime import (
    FlextCliUtilitiesRuntimeCommands,
    FlextCliUtilitiesRuntimeManagedStart,
)


class FlextCliUtilitiesRuntime(
    FlextCliUtilitiesRuntimeCommands,
    FlextCliUtilitiesRuntimeManagedStart,
):
    """Connect typed process components to the native subprocess owner."""


__all__: list[str] = ["FlextCliUtilitiesRuntime"]
