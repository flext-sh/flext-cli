"""Unit tests for the DAG pipeline engine.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableMapping
from typing import TYPE_CHECKING

import flext_cli
import tests
from tests.unit.cases.test_pipeline import TestsFlextCliPipelineHandlers

if TYPE_CHECKING:
    from pathlib import Path

from tests import p


class TestsFlextCliPipelineExecution(TestsFlextCliPipelineHandlers):
    """Covers stage execution, order and skipping."""

    @staticmethod
    def _fail_handler(stage_id: str) -> p.Cli.PipelineStage:
        """Build a handler that fails.

        Returns:
            The resulting ``p.Cli.PipelineStage``.

        """

        def handler(
            ctx: p.Cli.PipelineStageContext,
        ) -> p.Result[p.Cli.PipelineStageResult]:
            _ = ctx
            return tests.r[p.Cli.PipelineStageResult].fail(f"{stage_id} failed")

        return handler

    @staticmethod
    def _skip_always(ctx: p.Cli.PipelineStageContext) -> bool:
        _ = ctx
        return True

    def test_single_stage_ok(self, tmp_path: Path) -> None:
        """Single stage executes and returns ok."""
        stages = [flext_cli.cli.stage("alpha", handler=self._ok_handler("alpha"))]
        result = flext_cli.cli.pipeline(
            stages, context=flext_cli.cli.stage_context(tmp_path)
        )
        tests.tm.ok(result)
        pipeline = result.value
        tests.tm.ok(pipeline.success)
        tests.tm.that(len(pipeline.stages), eq=1)
        tests.tm.that(pipeline.stages[0].stage_id, eq="alpha")
        tests.tm.that(pipeline.stages[0].status, eq=tests.c.Cli.PipelineStageStatus.OK)

    @staticmethod
    def test_dependency_order(tmp_path: Path) -> None:
        """Stages execute in topological order — B depends on A."""
        execution_order: list[str] = []

        def tracking_handler(stage_id: str) -> p.Cli.PipelineStage:
            def handler(
                ctx: p.Cli.PipelineStageContext,
            ) -> p.Result[p.Cli.PipelineStageResult]:
                _ = ctx
                execution_order.append(stage_id)
                return flext_cli.cli.ok_stage(stage_id)

            return handler

        stages = flext_cli.cli.linear_pipeline(
            ("a", "b"),
            {"a": tracking_handler("a"), "b": tracking_handler("b")},
        )
        result = flext_cli.cli.pipeline(
            stages, context=flext_cli.cli.stage_context(tmp_path)
        )
        tests.tm.ok(result)
        tests.tm.that(execution_order, eq=["a", "b"])

    @staticmethod
    def test_shared_state_propagation(tmp_path: Path) -> None:
        """Stage B can read what stage A wrote to shared."""
        received: MutableMapping[str, tests.t.JsonValue | None] = {}

        def reader(
            ctx: p.Cli.PipelineStageContext,
        ) -> p.Result[p.Cli.PipelineStageResult]:
            received["from_a"] = ctx.shared.get("a_output")
            return flext_cli.cli.ok_stage("b")

        def writer(
            ctx: p.Cli.PipelineStageContext,
        ) -> p.Result[p.Cli.PipelineStageResult]:
            ctx.shared["a_output"] = "hello"
            return flext_cli.cli.ok_stage("a")

        stages = [
            flext_cli.cli.stage("a", handler=writer),
            flext_cli.cli.stage("b", depends_on=frozenset({"a"}), handler=reader),
        ]
        result = flext_cli.cli.pipeline(
            stages, context=flext_cli.cli.stage_context(tmp_path)
        )
        tests.tm.ok(result)
        tests.tm.that(received["from_a"], eq="hello")

    def test_pipeline_stops_on_failure(self, tmp_path: Path) -> None:
        """Pipeline always stops after its first failed stage."""
        stages = [
            flext_cli.cli.stage("a", handler=self._fail_handler("a")),
            flext_cli.cli.stage(
                "b", depends_on=frozenset({"a"}), handler=self._ok_handler("b")
            ),
        ]
        result = flext_cli.cli.pipeline(
            stages, context=flext_cli.cli.stage_context(tmp_path)
        )
        tests.tm.fail(result)

    def test_skip_predicate(self, tmp_path: Path) -> None:
        """Stage with skip_if returning True is skipped."""
        stages = [
            flext_cli.cli.stage(
                "skippable",
                handler=self._ok_handler("skippable"),
                skip_if=self._skip_always,
            ),
        ]
        result = flext_cli.cli.pipeline(
            stages, context=flext_cli.cli.stage_context(tmp_path)
        )
        tests.tm.ok(result)
        pipeline = result.value
        tests.tm.ok(pipeline.success)
        tests.tm.that(
            pipeline.stages[0].status, eq=tests.c.Cli.PipelineStageStatus.SKIPPED
        )


__all__: list[str] = ["TestsFlextCliPipelineExecution"]
