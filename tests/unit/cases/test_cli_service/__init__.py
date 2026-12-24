# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests.unit.cases.test Cli Service package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from tests.unit.cases.test_cli_service.app_execution import (
        TestsFlextCliServiceAppExecution,
    )
    from tests.unit.cases.test_cli_service.common_params import (
        TestsFlextCliServiceCommonParams,
    )
    from tests.unit.cases.test_cli_service.model_options import (
        TestsFlextCliServiceModelOptions,
    )
    from tests.unit.cases.test_cli_service.param_flags import (
        TestsFlextCliServiceParamFlags,
    )
    from tests.unit.cases.test_cli_service.result_routes import (
        TestsFlextCliServiceResultRoutes,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "TestsFlextCliServiceAppExecution": ".app_execution",
    "TestsFlextCliServiceCommonParams": ".common_params",
    "TestsFlextCliServiceModelOptions": ".model_options",
    "TestsFlextCliServiceParamFlags": ".param_flags",
    "TestsFlextCliServiceResultRoutes": ".result_routes",
}
__all__ = (
    "TestsFlextCliServiceAppExecution",
    "TestsFlextCliServiceCommonParams",
    "TestsFlextCliServiceModelOptions",
    "TestsFlextCliServiceParamFlags",
    "TestsFlextCliServiceResultRoutes",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
