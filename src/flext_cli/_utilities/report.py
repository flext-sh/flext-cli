"""Generic plain-text data reports.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._report import FlextCliUtilitiesReportRendering


class FlextCliUtilitiesReport(FlextCliUtilitiesReportRendering):
    """Generic plain-text data reports."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesReport",)
