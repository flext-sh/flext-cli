# AUTO-GENERATED FILE — Regenerate with: make check
"""Validate documents against JSON Schema without loading the engine early.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from flext_cli import p, t


class _FlextCliUtilitiesSchemaValidation:
    """Calls to ``FlextCliUtilitiesSchemaValidation``."""

    @staticmethod
    def schema_validate(data: t.JsonMapping, schema_path: Path) -> p.Result[bool]:
        """Validate ``data`` against the JSON Schema at ``schema_path`` → ``r[bool]``.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._schema import FlextCliUtilitiesSchemaValidation

        part = FlextCliUtilitiesSchemaValidation
        return part.schema_validate(data, schema_path)


class FlextCliUtilitiesSchema(_FlextCliUtilitiesSchemaValidation):
    """Schema validation operations."""


__all__: list[str] = ["FlextCliUtilitiesSchema"]
