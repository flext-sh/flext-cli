# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Utilities. Yaml package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._utilities._yaml.convert import FlextCliUtilitiesYamlConvert
    from flext_cli._utilities._yaml.editing import FlextCliUtilitiesYamlEditing
    from flext_cli._utilities._yaml.engine import FlextCliUtilitiesYamlEngine


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliUtilitiesYamlConvert": ".convert",
    "FlextCliUtilitiesYamlEditing": ".editing",
    "FlextCliUtilitiesYamlEngine": ".engine",
}
__all__ = (
    "FlextCliUtilitiesYamlConvert",
    "FlextCliUtilitiesYamlEditing",
    "FlextCliUtilitiesYamlEngine",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
