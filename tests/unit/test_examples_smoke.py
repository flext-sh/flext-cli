"""Smoke tests for flext-cli examples using the public cli facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from tests.unit.cases.test_examples_smoke import (
    TestsFlextCliExamplesSmokeAuthentication,
    TestsFlextCliExamplesSmokeFileFailures,
    TestsFlextCliExamplesSmokeGettingStarted,
    TestsFlextCliExamplesSmokeIntegration,
    TestsFlextCliExamplesSmokeValidation,
)


class TestsFlextCliExamplesSmoke(
    TestsFlextCliExamplesSmokeGettingStarted,
    TestsFlextCliExamplesSmokeFileFailures,
    TestsFlextCliExamplesSmokeAuthentication,
    TestsFlextCliExamplesSmokeIntegration,
    TestsFlextCliExamplesSmokeValidation,
):
    """Public facade for TestsFlextCliExamplesSmoke."""
