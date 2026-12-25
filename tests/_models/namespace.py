"""Pydantic models for flext-cli tests only.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_tests import m

from tests._models import TestsFlextCliModelsCli, TestsFlextCliModelsRuntime


class TestsFlextCliModelsNamespace:
    """Declares the Tests model namespace."""

    class Tests(TestsFlextCliModelsRuntime, TestsFlextCliModelsCli, m.Tests):
        """Test-specific model definitions for flext-cli."""


__all__: list[str] = ["TestsFlextCliModelsNamespace"]
