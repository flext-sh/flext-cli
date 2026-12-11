# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests. Protocols package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from tests._protocols.tests_cli import TestsFlextCliProtocolsTestsCli
    from tests._protocols.tests_runtime import TestsFlextCliProtocolsTestsRuntime


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "TestsFlextCliProtocolsTestsCli": ".tests_cli",
    "TestsFlextCliProtocolsTestsRuntime": ".tests_runtime",
}
__all__ = ("TestsFlextCliProtocolsTestsCli", "TestsFlextCliProtocolsTestsRuntime")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
