"""Keep the marked YAML model operations during their migration window.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._file_model_migration import (
    FlextCliUtilitiesFileModelMigrationYamlModels,
)


class FlextCliUtilitiesFileModelMigration(
    FlextCliUtilitiesFileModelMigrationYamlModels
):
    """Keep the marked YAML model operations during their migration window."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesFileModelMigration",)
