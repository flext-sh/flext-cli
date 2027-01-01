"""Shared file assertions and content parsing.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._file_test_helpers import (
    FlextCliUtilitiesFileTestHelpersAssertions,
)


class FlextCliUtilitiesFileTestHelpers(FlextCliUtilitiesFileTestHelpersAssertions):
    """Shared file assertions and content parsing."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesFileTestHelpers",)
