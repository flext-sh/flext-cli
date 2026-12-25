# AUTO-GENERATED FILE — Regenerate with: make check
"""Universal multi-format config loader shared through ``u.Cli.config_*``.

flext-cli **amplifies** the flext-core minimal config layer (ADR-005): it reuses
``u.config_merge`` / ``u.config_env_override`` (core, stdlib) and the existing
``u.Cli.yaml_safe_load`` / ``json_read`` / ``toml_read_json`` readers, adding
multi-format dispatch, directory loading, and JSON-Schema validation. It does
**not** re-implement merge, env-expansion, or the ``m.ConfigDocument`` record.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from flext_cli import p, t


class _FlextCliUtilitiesConfigLoading:
    """Calls to ``FlextCliUtilitiesConfigLoading``."""

    @staticmethod
    def config_decode[ModelT: t.BaseModelType](
        data: t.JsonMapping,
        model: type[ModelT],
        *,
        source_path: Path | None = None,
        metadata: p.BaseModel | None = None,
    ) -> ModelT:
        """Materialize a captured document through its native source grammar.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._config import FlextCliUtilitiesConfigLoading

        part = FlextCliUtilitiesConfigLoading
        return part.config_decode(
            data, model, source_path=source_path, metadata=metadata
        )

    @staticmethod
    def config_load(
        path: Path,
        *,
        schema_path: Path | None = None,
        expand_env: bool = True,
    ) -> p.Result[p.ConfigDocument]:
        """Load a YAML/JSON/TOML config into a validated ``m.ConfigDocument``.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._config import FlextCliUtilitiesConfigLoading

        part = FlextCliUtilitiesConfigLoading
        return part.config_load(path, schema_path=schema_path, expand_env=expand_env)


class _FlextCliUtilitiesConfigSchema:
    """Calls to ``FlextCliUtilitiesConfigSchema``."""

    @staticmethod
    def schema_validate(data: t.JsonMapping, schema_path: Path) -> p.Result[bool]:
        """Validate ``data`` against the JSON Schema at ``schema_path`` → ``r[bool]``.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._config import FlextCliUtilitiesConfigSchema

        part = FlextCliUtilitiesConfigSchema
        return part.schema_validate(data, schema_path)


class FlextCliUtilitiesConfig(
    _FlextCliUtilitiesConfigLoading, _FlextCliUtilitiesConfigSchema
):
    """Universal multi-format config load + schema validation (ADR-005)."""


__all__: list[str] = ["FlextCliUtilitiesConfig"]
