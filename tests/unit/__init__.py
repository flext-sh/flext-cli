# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests.unit package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from tests.unit.test_config_document_ingress import (
        TestsFlextCliConfigDocumentIngress,
    )
    from tests.unit.test_runtime_argv_verbatim import TestsFlextCliRuntimeArgvVerbatim
    from tests.unit.test_runtime_executable_and_deadline import (
        TestsFlextCliRuntimeExecutableAndDeadline,
    )
    from tests.unit.test_service_route_selection import (
        TestsFlextCliServiceRouteSelection,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "TestsFlextCliConfigDocumentIngress": ".test_config_document_ingress",
    "TestsFlextCliRuntimeArgvVerbatim": ".test_runtime_argv_verbatim",
    "TestsFlextCliRuntimeExecutableAndDeadline": (
        ".test_runtime_executable_and_deadline"
    ),
    "TestsFlextCliServiceRouteSelection": ".test_service_route_selection",
}
__all__ = (
    "TestsFlextCliConfigDocumentIngress",
    "TestsFlextCliRuntimeArgvVerbatim",
    "TestsFlextCliRuntimeExecutableAndDeadline",
    "TestsFlextCliServiceRouteSelection",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
