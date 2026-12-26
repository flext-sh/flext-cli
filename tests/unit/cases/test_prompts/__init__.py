# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests.unit.cases.test Prompts package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from tests.unit.cases.test_prompts.edge_cases import TestsFlextCliPromptsEdgeCases
    from tests.unit.cases.test_prompts.interaction import (
        TestsFlextCliPromptsInteraction,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "TestsFlextCliPromptsEdgeCases": ".edge_cases",
    "TestsFlextCliPromptsInteraction": ".interaction",
}
__all__ = ("TestsFlextCliPromptsEdgeCases", "TestsFlextCliPromptsInteraction")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
