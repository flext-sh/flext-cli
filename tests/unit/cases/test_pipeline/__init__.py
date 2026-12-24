# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests.unit.cases.test Pipeline package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from tests.unit.cases.test_pipeline.concurrency import (
        TestsFlextCliPipelineConcurrency,
    )
    from tests.unit.cases.test_pipeline.execution import TestsFlextCliPipelineExecution
    from tests.unit.cases.test_pipeline.failures import TestsFlextCliPipelineFailures
    from tests.unit.cases.test_pipeline.testsflextclipipelinehandlers import (
        TestsFlextCliPipelineHandlers,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "TestsFlextCliPipelineConcurrency": ".concurrency",
    "TestsFlextCliPipelineExecution": ".execution",
    "TestsFlextCliPipelineFailures": ".failures",
    "TestsFlextCliPipelineHandlers": ".testsflextclipipelinehandlers",
}
__all__ = (
    "TestsFlextCliPipelineConcurrency",
    "TestsFlextCliPipelineExecution",
    "TestsFlextCliPipelineFailures",
    "TestsFlextCliPipelineHandlers",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
