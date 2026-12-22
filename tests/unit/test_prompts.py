"""Behavioral tests for the prompts service.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from tests.unit.cases.test_prompts import (
    TestsFlextCliPromptsEdgeCases,
    TestsFlextCliPromptsInteraction,
)


class TestsFlextCliPrompts(
    TestsFlextCliPromptsInteraction, TestsFlextCliPromptsEdgeCases
):
    """Public facade for TestsFlextCliPrompts."""
