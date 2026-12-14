"""Heavy ``u.Cli`` utility namespace materialized on demand.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from flext_cli import _utilities, m, t
from flext_cli._utilities import (
    FlextCliUtilitiesAuth,
    FlextCliUtilitiesCmd,
    FlextCliUtilitiesCommands,
    FlextCliUtilitiesConversion,
    FlextCliUtilitiesDag,
    FlextCliUtilitiesDocuments,
    FlextCliUtilitiesEnv,
    FlextCliUtilitiesFileChanges,
    FlextCliUtilitiesFiles,
    FlextCliUtilitiesFileTestHelpers,
    FlextCliUtilitiesFormatters,
    FlextCliUtilitiesFramework,
    FlextCliUtilitiesJson,
    FlextCliUtilitiesMarkdown,
    FlextCliUtilitiesMatching,
    FlextCliUtilitiesOptionsFields,
    FlextCliUtilitiesOutput,
    FlextCliUtilitiesParams,
    FlextCliUtilitiesPipeline,
    FlextCliUtilitiesProcesses,
    FlextCliUtilitiesPrompts,
    FlextCliUtilitiesReport,
    FlextCliUtilitiesRuntime,
    FlextCliUtilitiesSettings,
    FlextCliUtilitiesTables,
    FlextCliUtilitiesTemplate,
    FlextCliUtilitiesToml,
    FlextCliUtilitiesValidation,
    FlextCliUtilitiesXlsx,
    FlextCliUtilitiesYaml,
)

if TYPE_CHECKING:
    from pathlib import Path

    from flext_cli import p


class FlextCliUtilitiesCli(
    FlextCliUtilitiesAuth,
    FlextCliUtilitiesCmd,
    FlextCliUtilitiesCommands,
    FlextCliUtilitiesConversion,
    FlextCliUtilitiesDag,
    FlextCliUtilitiesEnv,
    FlextCliUtilitiesTemplate,
    FlextCliUtilitiesFileTestHelpers,
    FlextCliUtilitiesFileChanges,
    FlextCliUtilitiesFiles,
    FlextCliUtilitiesFormatters,
    FlextCliUtilitiesFramework,
    FlextCliUtilitiesJson,
    FlextCliUtilitiesMarkdown,
    FlextCliUtilitiesMatching,
    FlextCliUtilitiesOptionsFields,
    FlextCliUtilitiesOutput,
    FlextCliUtilitiesParams,
    FlextCliUtilitiesPipeline,
    FlextCliUtilitiesPrompts,
    FlextCliUtilitiesReport,
    FlextCliUtilitiesProcesses,
    FlextCliUtilitiesRuntime,
    FlextCliUtilitiesSettings,
    FlextCliUtilitiesTables,
    FlextCliUtilitiesToml,
    FlextCliUtilitiesValidation,
    FlextCliUtilitiesXlsx,
    FlextCliUtilitiesDocuments,
    FlextCliUtilitiesYaml,
):
    """Compose utilities; DOCX and PPTX owners load here, XLSX on its operation."""

    model_config: ClassVar[t.ConfigDict] = m.ConfigDict(ignored_types=(type,))

    @staticmethod
    def config_decode[ModelT: t.BaseModelType](
        data: t.JsonMapping,
        model: type[ModelT],
        *,
        source_path: Path | None = None,
        metadata: p.BaseModel | None = None,
    ) -> ModelT:
        """Delegate to the CLI configuration adapter."""
        return _utilities.FlextCliUtilitiesConfig.config_decode(
            data=data,
            model=model,
            source_path=source_path,
            metadata=metadata,
        )

    @staticmethod
    def config_load(
        path: Path,
        *,
        schema_path: Path | None = None,
        expand_env: bool = True,
    ) -> p.Result[p.ConfigDocument]:
        """Delegate to the CLI configuration adapter."""
        return _utilities.FlextCliUtilitiesConfig.config_load(
            path=path,
            schema_path=schema_path,
            expand_env=expand_env,
        )

    @staticmethod
    def schema_validate(data: t.JsonMapping, schema_path: Path) -> p.Result[bool]:
        """Delegate to the CLI configuration adapter."""
        return _utilities.FlextCliUtilitiesConfig.schema_validate(
            data=data,
            schema_path=schema_path,
        )


__all__: tuple[str, ...] = ("FlextCliUtilitiesCli",)
