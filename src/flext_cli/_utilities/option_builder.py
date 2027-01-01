"""Build CLI option declarations from the typed models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._option_builder import (
    FlextCliUtilitiesOptionBuilderDeclaration,
)


class FlextCliUtilitiesOptionBuilder(FlextCliUtilitiesOptionBuilderDeclaration):
    """Build CLI option declarations from the typed models."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesOptionBuilder",)
