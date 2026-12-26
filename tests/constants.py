# AUTO-GENERATED FILE — Regenerate with: make check
"""Constants for flext-cli tests.

Provides TestsFlextCliConstants, extending FlextTestsConstants with flext-cli-specific
constants using COMPOSITION INHERITANCE.

Inheritance hierarchy:
- FlextTestsConstants (flext_tests) - Provides .Tests.* namespace
- c (production) - Provides .Cli.* namespace

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from examples import ExamplesFlextCliConstants
from tests._constants import (
    TestsFlextCliConstantsCore,
    TestsFlextCliConstantsNamespace,
    TestsFlextCliConstantsRulesOptions,
    TestsFlextCliConstantsYamlOutput,
)


class TestsFlextCliConstants(
    ExamplesFlextCliConstants,
    TestsFlextCliConstantsCore,
    TestsFlextCliConstantsRulesOptions,
    TestsFlextCliConstantsYamlOutput,
    TestsFlextCliConstantsNamespace,
):
    """Public facade for TestsFlextCliConstants."""


c = TestsFlextCliConstants
__all__: list[str] = ["TestsFlextCliConstants", "c"]
