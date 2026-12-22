"""Unit tests for the DAG pipeline engine.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import flext_infra

import flext_cli
import tests
from tests.unit.cases.test_pipeline import TestsFlextCliPipelineHandlers

if TYPE_CHECKING:
    from pathlib import Path

from tests import p


class TestsFlextCliPipelineFailures(TestsFlextCliPipelineHandlers):
    """Covers cycles, unknown dependencies and stage errors."""

    def test_cycle_detection(self, tmp_path: Path) -> None:
        """Circular dependencies produce a failure result."""
        stages = [
            flext_cli.cli.stage(
                "a", depends_on=frozenset({"b"}), handler=self._ok_handler("a")
            ),
            flext_cli.cli.stage(
                "b", depends_on=frozenset({"a"}), handler=self._ok_handler("b")
            ),
        ]
        result = flext_cli.cli.pipeline(
            stages, context=flext_cli.cli.stage_context(tmp_path)
        )
        tests.tm.fail(result, has="cyclic dependency graph: a -> b -> a")

    def test_unknown_dependency_fails_before_any_stage(self, tmp_path: Path) -> None:
        """A dependency on an undeclared stage fails loud; no stage runs."""
        call_count = 0

        def counting(
            ctx: p.Cli.PipelineStageContext,
        ) -> p.Result[p.Cli.PipelineStageResult]:
            nonlocal call_count
            call_count += 1
            return self._ok_handler("a")(ctx)

        stages = [
            flext_cli.cli.stage("a", depends_on=frozenset({"ghost"}), handler=counting)
        ]
        result = flext_cli.cli.pipeline(
            stages, context=flext_cli.cli.stage_context(tmp_path)
        )
        tests.tm.fail(result, has="outside the graph: ghost")
        tests.tm.that(call_count, eq=0)

    @staticmethod
    def test_failure_result_runs_stage_once(tmp_path: Path) -> None:
        """A failed stage result stops after its first execution."""
        call_count = 0

        def failing(
            ctx: p.Cli.PipelineStageContext,
        ) -> p.Result[p.Cli.PipelineStageResult]:
            nonlocal call_count
            _ = ctx
            call_count += 1
            return tests.r[p.Cli.PipelineStageResult].fail("stage failed")

        stages = [flext_cli.cli.stage("failure", handler=failing)]
        result = flext_cli.cli.pipeline(
            stages, context=flext_cli.cli.stage_context(tmp_path)
        )
        tests.tm.fail(result)
        tests.tm.that(call_count, eq=1)

    @staticmethod
    def test_stage_exception_escapes_first_execution(tmp_path: Path) -> None:
        """The first stage exception escapes without normalization or retry."""
        call_count = 0
        error_message = "boom"

        def exploding(
            ctx: p.Cli.PipelineStageContext,
        ) -> p.Result[p.Cli.PipelineStageResult]:
            nonlocal call_count
            _ = ctx
            call_count += 1
            raise ValueError(error_message)

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match=error_message
        ):
            flext_cli.cli.pipeline(
                [flext_cli.cli.stage("boom", handler=exploding)],
                context=flext_cli.cli.stage_context(tmp_path),
            )
        tests.tm.that(call_count, eq=1)

    @staticmethod
    def test_empty_pipeline(tmp_path: Path) -> None:
        """Empty pipeline returns ok with no stages."""
        result = flext_cli.cli.pipeline(
            [], context=flext_cli.cli.stage_context(tmp_path)
        )
        tests.tm.ok(result)
        tests.tm.ok(result.value.success)
        tests.tm.that(len(result.value.stages), eq=0)

    def test_total_duration_tracked(self, tmp_path: Path) -> None:
        """Pipeline tracks total duration."""
        stages = [flext_cli.cli.stage("a", handler=self._ok_handler("a"))]
        result = flext_cli.cli.pipeline(
            stages, context=flext_cli.cli.stage_context(tmp_path)
        )
        tests.tm.ok(result)
        tests.tm.that(result.value.total_duration_ms, gte=0.0)

    @staticmethod
    def test_stage_raise_escapes_without_result_normalization(
        tmp_path: Path,
    ) -> None:
        """A stage handler exception escapes; exceptions are never normalized."""
        error_message = "intentional explosion"

        def exploding(
            ctx: p.Cli.PipelineStageContext,
        ) -> p.Result[p.Cli.PipelineStageResult]:
            _ = ctx
            raise ValueError(error_message)

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match=error_message
        ):
            flext_cli.cli.pipeline(
                [flext_cli.cli.stage("boom", handler=exploding)],
                context=flext_cli.cli.stage_context(tmp_path),
            )


__all__: list[str] = ["TestsFlextCliPipelineFailures"]
