"""Real Typer integration tests for the public flext-cli CLI facade.

Behavioral suite: every case exercises the public ``flext_cli.cli`` facade and
asserts observable contract only — command return values, Typer ``exit_code`` /
``stdout``, and ``r[T]`` outcomes (``tm.ok`` / ``tm.fail`` / ``result.error``).
No private attribute access, no mocking of internal collaborators.

The cases are split into MRO mixin parts under ``_cases`` purely for the
200-LOC module cap. They are aliased to non-``Test`` names here so pytest
collects them exactly once, through the single ``TestsFlextCliService`` facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_infra import FlextInfraTestRunner

from tests.unit.cases.test_cli_service import (
    TestsFlextCliServiceAppExecution,
    TestsFlextCliServiceCommonParams,
    TestsFlextCliServiceModelOptions,
    TestsFlextCliServiceParamFlags,
    TestsFlextCliServiceResultRoutes,
)


@FlextInfraTestRunner.nodes.mark.usefixtures("preserve_logging")
class TestsFlextCliService(
    TestsFlextCliServiceCommonParams,
    TestsFlextCliServiceModelOptions,
    TestsFlextCliServiceParamFlags,
    TestsFlextCliServiceAppExecution,
    TestsFlextCliServiceResultRoutes,
):
    """Public behavioral suite for the flext-cli CLI facade."""
