"""Native process lifecycle for the FLEXT CLI.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessEntry


class FlextCliProcess(FlextCliUtilitiesRuntimeProcessEntry):
    """Public lifecycle for an owned FLEXT CLI process."""


__all__: list[str] = ["FlextCliProcess"]
