# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Utilities. File Model Migration package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._utilities._file_model_migration.yaml_models import (
        FlextCliUtilitiesFileModelMigrationYamlModels,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliUtilitiesFileModelMigrationYamlModels": ".yaml_models",
}
__all__ = ("FlextCliUtilitiesFileModelMigrationYamlModels",)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
