"""YAML operations shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._yaml import (
    FlextCliUtilitiesYamlDocuments,
    FlextCliUtilitiesYamlEditing,
)


class FlextCliUtilitiesYaml(
    FlextCliUtilitiesYamlDocuments,
    FlextCliUtilitiesYamlEditing,
):
    """Provide strict YAML reading, serialization and round-trip editing."""


__all__: list[str] = ["FlextCliUtilitiesYaml"]
