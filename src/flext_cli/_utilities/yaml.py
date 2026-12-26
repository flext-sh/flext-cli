"""Compose YAML utilities.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEditing


class FlextCliUtilitiesYaml(FlextCliUtilitiesYamlEditing):
    """Provide YAML operations through their domain owners."""


__all__: list[str] = ["FlextCliUtilitiesYaml"]
