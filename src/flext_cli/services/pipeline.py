"""Pipeline DSL service exposed through the flext-cli public facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence
from typing import TYPE_CHECKING

import flext_cli
from flext_cli import c, p, s

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

    from flext_cli import t


class FlextCliPipeline(s[p.Cli.RuntimeStatus]):
    """Expose the canonical pipeline DSL through the service layer."""

    @staticmethod
    def stage_context(
        repository_root: Path,
        *,
        shared: t.MutableJsonMapping | None = None,
        settings: t.JsonMapping | None = None,
    ) -> p.Cli.PipelineStageContext:
        """Build one validated stage context from the public DSL.

        Args:
            repository_root: Repository root the stages operate within.
            shared: Optional mutable mapping shared across stages.
            settings: Optional read-only settings mapping for stages.

        Returns:
            The resulting ``m.Cli.PipelineStageContext``.

        """
        return flext_cli.m.Cli.PipelineStageContext.model_validate({
            "repository_root": repository_root,
            "shared": {} if shared is None else shared,
            "settings": {} if settings is None else settings,
        })

    @staticmethod
    def stage(
        stage_id: str,
        *,
        handler: p.Cli.PipelineStage,
        depends_on: Sequence[str] | frozenset[str] = (),
        skip_if: p.Cli.PipelineSkipPredicate | None = None,
    ) -> p.Cli.PipelineStageSpec:
        """Build one declarative stage spec from the public DSL.

        Args:
            stage_id: Unique identifier of the stage.
            handler: Callable that executes the stage.
            depends_on: Identifiers of stages that must complete first.
            skip_if: Optional predicate that skips the stage when it returns
                true.

        Returns:
            The resulting ``m.Cli.PipelineStageSpec``.

        """
        return flext_cli.m.Cli.PipelineStageSpec.model_validate({
            "stage_id": stage_id,
            "depends_on": frozenset(depends_on),
            "handler": handler,
            "skip_if": skip_if,
        })

    @staticmethod
    def stage_result(
        stage_id: str,
        *,
        status: t.Cli.PipelineStageStatus = c.Cli.PipelineStageStatus.OK,
        output: t.JsonMapping | None = None,
        error: str | None = None,
    ) -> p.Cli.PipelineStageResult:
        """Build one typed stage result payload.

        The stage duration is not a DSL input: the pipeline executor measures
        each stage and stamps ``duration_ms`` on the result it returns.

        Args:
            stage_id: Identifier of the stage that produced the result.
            status: Stage outcome status; defaults to the OK status.
            output: Optional JSON mapping produced by the stage.
            error: Optional error message when the stage failed.

        Returns:
            The resulting ``m.Cli.PipelineStageResult``.

        """
        return flext_cli.m.Cli.PipelineStageResult.model_validate({
            "stage_id": stage_id,
            "status": status,
            "output": {} if output is None else output,
            "error": error,
        })

    @classmethod
    def ok_stage(
        cls,
        stage_id: str,
        *,
        output: t.JsonMapping | None = None,
    ) -> p.Result[p.Cli.PipelineStageResult]:
        """Return one successful stage result via the canonical ``r`` API.

        Args:
            stage_id: Identifier of the successful stage.
            output: Optional JSON mapping produced by the stage.

        Returns:
            One successful stage result via the canonical ``r`` API.

        """
        return flext_cli.r[p.Cli.PipelineStageResult].ok(
            cls.stage_result(
                stage_id,
                status=c.Cli.PipelineStageStatus.OK,
                output=output,
            ),
        )

    @classmethod
    def linear_pipeline(
        cls,
        stage_order: Sequence[str],
        handlers: Mapping[str, p.Cli.PipelineStage],
        *,
        skip_by_stage: Mapping[str, p.Cli.PipelineSkipPredicate] | None = None,
    ) -> Sequence[p.Cli.PipelineStageSpec]:
        """Build a linear dependency chain from ordered stage handlers.

        Args:
            stage_order: Ordered stage identifiers forming the chain.
            handlers: Mapping of stage identifier to its handler.
            skip_by_stage: Optional mapping of stage identifier to its skip
                predicate.

        Returns:
            The resulting ``Sequence[p.Cli.PipelineStageSpec]``.

        """
        skips = skip_by_stage or {}
        stage_list: MutableSequence[p.Cli.PipelineStageSpec] = []
        previous_stage_id: str | None = None
        for stage_id in stage_order:
            stage_list.append(
                cls.stage(
                    stage_id,
                    handler=handlers[stage_id],
                    depends_on=()
                    if previous_stage_id is None
                    else (previous_stage_id,),
                    skip_if=skips.get(stage_id),
                ),
            )
            previous_stage_id = stage_id
        return tuple(stage_list)

    def pipeline(
        self,
        stages: Sequence[p.Cli.PipelineStageSpec],
        *,
        context: p.Cli.PipelineStageContext,
        logger: p.Logger | None = None,
    ) -> p.Result[p.Cli.PipelineResult]:
        """Execute a pipeline through the public CLI DSL surface.

        Args:
            stages: Ordered stage specifications to execute.
            context: Validated context shared by the stages.
            logger: Optional logger; the service logger applies when omitted.

        Returns:
            The resulting ``p.Result[p.Cli.PipelineResult]``.

        """
        return flext_cli.u.Cli.execute_pipeline(
            stages, context, logger=logger or self.logger
        )


__all__: MutableSequence[str] = ["FlextCliPipeline"]
