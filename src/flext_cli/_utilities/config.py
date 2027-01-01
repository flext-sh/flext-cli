"""Multi-format configuration loading and decoding (ADR-005).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._config import FlextCliUtilitiesConfigLoading


class FlextCliUtilitiesConfig(FlextCliUtilitiesConfigLoading):
    """Multi-format configuration loading and decoding (ADR-005)."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesConfig",)
