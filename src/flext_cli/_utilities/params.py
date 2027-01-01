"""Parameter resolution and application for CLI settings.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._params import FlextCliUtilitiesParamsResolution


class FlextCliUtilitiesParams(FlextCliUtilitiesParamsResolution):
    """Parameter resolution and application for CLI settings."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesParams",)
