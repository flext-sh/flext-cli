"""Public contract coverage tests for the flext-cli facade and models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from tests.unit.cases.test_public_contracts_cov import (
    TestsFlextCliPublicContractsCoverageModels,
    TestsFlextCliPublicContractsCoveragePipeline,
    TestsFlextCliPublicContractsCoverageSettings,
)


class TestsFlextCliPublicContractsCoverage(
    TestsFlextCliPublicContractsCoverageSettings,
    TestsFlextCliPublicContractsCoverageModels,
    TestsFlextCliPublicContractsCoveragePipeline,
):
    """Public facade for TestsFlextCliPublicContractsCoverage."""
