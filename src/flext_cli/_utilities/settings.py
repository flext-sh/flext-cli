"""Settings and selector operations of the CLI.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._settings import FlextCliUtilitiesSettingsSelectors


class FlextCliUtilitiesSettings(FlextCliUtilitiesSettingsSelectors):
    """Settings and selector operations of the CLI."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesSettings",)
