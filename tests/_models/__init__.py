# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests. Models package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from tests._models.tests_cli import TestsFlextCliModelsCli
    from tests._models.tests_runtime import TestsFlextCliModelsRuntime
    from tests._models.testsflextclimodels_part_01 import TestsFlextCliModelsPart01


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "TestsFlextCliModelsCli": ".tests_cli",
    "TestsFlextCliModelsPart01": ".testsflextclimodels_part_01",
    "TestsFlextCliModelsRuntime": ".tests_runtime",
}
__all__ = (
    "TestsFlextCliModelsCli",
    "TestsFlextCliModelsPart01",
    "TestsFlextCliModelsRuntime",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
