"""Compose managed external processes behind ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._processes import FlextCliUtilitiesProcessesStart


class FlextCliUtilitiesProcesses(FlextCliUtilitiesProcessesStart):
    """Start managed external processes."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesProcesses",)
