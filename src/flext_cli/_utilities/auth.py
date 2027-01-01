"""Authentication helpers of the CLI services.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._auth import FlextCliUtilitiesAuthCredentials


class FlextCliUtilitiesAuth(FlextCliUtilitiesAuthCredentials):
    """Authentication helpers of the CLI services."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesAuth",)
