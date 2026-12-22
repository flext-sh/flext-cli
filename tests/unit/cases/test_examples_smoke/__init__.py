# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests.unit.cases.test Examples Smoke package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from tests.unit.cases.test_examples_smoke.authentication import (
        TestsFlextCliExamplesSmokeAuthentication,
    )
    from tests.unit.cases.test_examples_smoke.file_failures import (
        TestsFlextCliExamplesSmokeFileFailures,
    )
    from tests.unit.cases.test_examples_smoke.getting_started import (
        TestsFlextCliExamplesSmokeGettingStarted,
    )
    from tests.unit.cases.test_examples_smoke.integration import (
        TestsFlextCliExamplesSmokeIntegration,
    )
    from tests.unit.cases.test_examples_smoke.validation import (
        TestsFlextCliExamplesSmokeValidation,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "TestsFlextCliExamplesSmokeAuthentication": ".authentication",
    "TestsFlextCliExamplesSmokeFileFailures": ".file_failures",
    "TestsFlextCliExamplesSmokeGettingStarted": ".getting_started",
    "TestsFlextCliExamplesSmokeIntegration": ".integration",
    "TestsFlextCliExamplesSmokeValidation": ".validation",
}
__all__ = (
    "TestsFlextCliExamplesSmokeAuthentication",
    "TestsFlextCliExamplesSmokeFileFailures",
    "TestsFlextCliExamplesSmokeGettingStarted",
    "TestsFlextCliExamplesSmokeIntegration",
    "TestsFlextCliExamplesSmokeValidation",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
