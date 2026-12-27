"""Lightweight public utility boundary for dependency graphs.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._dag import (
    FlextCliUtilitiesDagGraph,
    FlextCliUtilitiesDagWaves,
)

class FlextCliUtilitiesDag(
    FlextCliUtilitiesDagGraph,
    FlextCliUtilitiesDagWaves,
):
    """Compose dependency ordering and graph operations."""


__all__: list[str] = ["FlextCliUtilitiesDag"]
