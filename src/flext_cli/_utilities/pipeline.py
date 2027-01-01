"""Dependency-ordered pipeline execution.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._pipeline import FlextCliUtilitiesPipelineExecution


class FlextCliUtilitiesPipeline(FlextCliUtilitiesPipelineExecution):
    """Dependency-ordered pipeline execution."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesPipeline",)
