"""Generic TOML helpers shared through ``u.Cli.toml_*``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_cli import c, e, r
from flext_cli._utilities._toml import (
    FlextCliUtilitiesTomlConversion,
    FlextCliUtilitiesTomlDocuments,
)

if TYPE_CHECKING:
    from flext_cli import p, t


if TYPE_CHECKING:
    from pathlib import Path


class FlextCliUtilitiesTomlMappingWrites:
    """Writes mappings as TOML files."""

    @staticmethod
    def toml_write_mapping(path: Path, mapping: t.JsonMapping) -> p.Result[bool]:
        """Write one validated plain mapping as TOML through the canonical writer.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        try:
            document = (FlextCliUtilitiesTomlConversion).toml_document_from_mapping(
                mapping
            )
        except c.EXC_TYPE_VALIDATION as exc:
            return e.fail_validation("TOML build", error=exc, result_type=r[bool])
        return FlextCliUtilitiesTomlDocuments.toml_write_document(path, document)


__all__: list[str] = ["FlextCliUtilitiesTomlMappingWrites"]
