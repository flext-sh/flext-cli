"""Shared pipeline stage handler builders for the split pipeline test parts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import flext_cli

if TYPE_CHECKING:
    from tests import p


class TestsFlextCliPipelineHandlers:
    """Single owner of the pipeline stage handler builders."""

    @staticmethod
    def _ok_handler(stage_id: str, output_key: str = "done") -> p.Cli.PipelineStage:
        """Build a handler that succeeds and writes to shared.

        Returns:
            The resulting ``p.Cli.PipelineStage``.

        """

        def handler(
            ctx: p.Cli.PipelineStageContext,
        ) -> p.Result[p.Cli.PipelineStageResult]:
            ctx.shared[output_key] = stage_id
            return flext_cli.cli.ok_stage(
                stage_id,
                output={output_key: stage_id},
            )

        return handler


__all__: list[str] = ["TestsFlextCliPipelineHandlers"]
