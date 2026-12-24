# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests.unit.cases.test Public Contracts Cov package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from tests.unit.cases.test_public_contracts_cov.models import (
        TestsFlextCliPublicContractsCoverageModels,
    )
    from tests.unit.cases.test_public_contracts_cov.pipeline import (
        TestsFlextCliPublicContractsCoveragePipeline,
    )
    from tests.unit.cases.test_public_contracts_cov.settings import (
        TestsFlextCliPublicContractsCoverageSettings,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "TestsFlextCliPublicContractsCoverageModels": ".models",
    "TestsFlextCliPublicContractsCoveragePipeline": ".pipeline",
    "TestsFlextCliPublicContractsCoverageSettings": ".settings",
}
__all__ = (
    "TestsFlextCliPublicContractsCoverageModels",
    "TestsFlextCliPublicContractsCoveragePipeline",
    "TestsFlextCliPublicContractsCoverageSettings",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
