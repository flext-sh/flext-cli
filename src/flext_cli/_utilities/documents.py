"""Lightweight public utility boundary for DOCX and PPTX bytes.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._documents import (
    FlextCliUtilitiesDocxReader,
    FlextCliUtilitiesDocxRenderer,
    FlextCliUtilitiesPptxReader,
    FlextCliUtilitiesPptxRenderer,
)


class FlextCliUtilitiesDocuments(
    FlextCliUtilitiesDocxReader,
    FlextCliUtilitiesDocxRenderer,
    FlextCliUtilitiesPptxReader,
    FlextCliUtilitiesPptxRenderer,
):
    """Declare the document operations for lazy facade generation."""


__all__: list[str] = ["FlextCliUtilitiesDocuments"]
