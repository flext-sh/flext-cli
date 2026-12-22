"""Public contract coverage tests for the flext-cli facade and models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import flext_cli
import tests
from tests import p

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliPublicContractsCoveragePipeline:
    """Covers public pipeline model contracts."""

    @staticmethod
    def test_public_pipeline_model_contracts(tmp_path: Path) -> None:
        """Verify that public pipeline model contracts."""
        context = flext_cli.cli.stage_context(tmp_path, settings={"mode": "test"})

        def stage_handler(
            ctx: p.Cli.PipelineStageContext,
        ) -> p.Result[p.Cli.PipelineStageResult]:
            return tests.r[p.Cli.PipelineStageResult].ok(
                tests.m.Cli.PipelineStageResult.model_validate({
                    "stage_id": "build",
                    "status": tests.c.Cli.PipelineStageStatus.OK,
                    "output": {"workspace": str(ctx.repository_root)},
                }),
            )

        fetch_spec = flext_cli.cli.stage("fetch", handler=stage_handler)
        spec = flext_cli.cli.stage(
            "build", handler=stage_handler, depends_on=("fetch",)
        )
        pipeline = tests.m.Cli.PipelineResult.model_validate({
            "stages": [
                flext_cli.cli.stage_result(
                    "ok", status=tests.c.Cli.PipelineStageStatus.OK
                ),
                flext_cli.cli.stage_result(
                    "fail",
                    status=tests.c.Cli.PipelineStageStatus.FAILED,
                    error="boom",
                ),
                flext_cli.cli.stage_result(
                    "skip", status=tests.c.Cli.PipelineStageStatus.SKIPPED
                ),
            ],
            "total_duration_ms": 10.5,
        })
        stage_result = spec.handler(context)
        pipeline_run = flext_cli.cli.pipeline(
            (fetch_spec, spec),
            context=flext_cli.cli.stage_context(tmp_path, settings={"mode": "test"}),
        )

        tests.tm.that(flext_cli.FlextCli.fetch_global(), is_=p.Cli.PipelineService)
        tests.tm.that(context.settings, eq={"mode": "test"})
        tests.tm.fail(pipeline.success)
        tests.tm.that([stage.stage_id for stage in pipeline.failed_stages], eq=["fail"])
        tests.tm.that(
            [stage.stage_id for stage in pipeline.skipped_stages], eq=["skip"]
        )
        tests.tm.ok(stage_result)
        tests.tm.that(stage_result.value.output, eq={"workspace": str(tmp_path)})
        tests.tm.ok(pipeline_run)
        tests.tm.ok(pipeline_run.value.success)


__all__: list[str] = ["TestsFlextCliPublicContractsCoveragePipeline"]
