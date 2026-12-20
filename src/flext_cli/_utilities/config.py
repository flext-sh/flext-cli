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

import os
from collections.abc import MutableSequence
from typing import TYPE_CHECKING

from flext_core import r, u

import flext_cli
from flext_cli import _utilities, p, t
from flext_cli._utilities import _toml

if TYPE_CHECKING:
    from pathlib import Path


class FlextCliUtilitiesConfig:
    """Universal multi-format config load + schema validation (ADR-005)."""

    @staticmethod
    def config_decode[ModelT: t.BaseModelType](
        data: t.JsonMapping,
        model: type[ModelT],
        *,
        source_path: Path | None = None,
        metadata: p.BaseModel | None = None,
    ) -> ModelT:
        """Materialize a captured document through its native source grammar.

        Parsing remains with the elected YAML/JSON/TOML owner. This method
        performs no I/O, serialization or per-field conversion. DocumentInput
        annotations decode their representation before strict domain validation;
        ordinary Python model constructors retain their original contract.

        Returns:
            The validated domain model retaining enum members.

        Raises:
            ValidationError: Native validation failed; its source note is retained.

        """
        context: t.DocumentInputContext[p.BaseModel | None] = {
            "kind": flext_cli.c.ValidationInputKind.DOCUMENT,
            "metadata": metadata,
        }
        try:
            return model.model_validate(data, context=context)
        except flext_cli.m.ValidationError as exc:
            if source_path is not None:
                exc.add_note(f"Document source: {source_path}")
            raise

    @staticmethod
    def _read_by_suffix(path: Path) -> p.Result[t.JsonMapping]:
        """Dispatch to the reader matching ``path`` suffix; reuse core cli readers.

        Returns:
            The resulting ``p.Result[t.JsonMapping]``.

        """
        suffix = path.suffix.lower()
        if suffix in {flext_cli.c.CONFIG_YAML_SUFFIX, ".yml"}:
            return u.Yaml.yaml_safe_load(path)
        if suffix == flext_cli.c.CONFIG_JSON_SUFFIX:
            return _utilities.FlextCliUtilitiesJson.json_read(path)
        if suffix == flext_cli.c.CONFIG_TOML_SUFFIX:
            return _toml.FlextCliUtilitiesTomlPart06.toml_read_json(path)
        return r[t.JsonMapping].fail(
            f"{flext_cli.c.Cli.ERR_CONFIG_UNSUPPORTED_FORMAT}: {path}"
        )

    @staticmethod
    def config_load(
        path: Path,
        *,
        schema_path: Path | None = None,
        expand_env: bool = True,
    ) -> p.Result[p.ConfigDocument]:
        """Load a YAML/JSON/TOML config into a validated ``m.ConfigDocument``.

        Reuses core ``u.config_env_override`` for ``${VAR}`` expansion and
        ``u.Cli.schema_validate`` for optional JSON-Schema validation.

        Returns:
            The resulting ``p.Result[p.ConfigDocument]``.

        """
        read = FlextCliUtilitiesConfig._read_by_suffix(path)
        if read.failure:
            return r[p.ConfigDocument].from_failure(read)
        data: t.JsonValue = dict(read.value)
        if expand_env:
            data = u.config_env_override(data, dict(os.environ))
        if not isinstance(data, dict):
            return r[p.ConfigDocument].fail(
                f"{flext_cli.c.ERR_CONFIG_NOT_MAPPING}: {path}"
            )
        if schema_path is not None:
            validated = FlextCliUtilitiesConfig.schema_validate(data, schema_path)
            if validated.failure:
                return r[p.ConfigDocument].from_failure(validated)
        return r[p.ConfigDocument].ok(
            flext_cli.m.ConfigDocument(
                data=data,
                source_path=str(path),
                schema_ref=str(schema_path) if schema_path is not None else None,
            ),
        )

    @staticmethod
    def schema_validate(data: t.JsonMapping, schema_path: Path) -> p.Result[bool]:
        """Validate ``data`` against the JSON Schema at ``schema_path`` → ``r[bool]``.

        The schema's own ``$schema`` selects the draft; Draft 2020-12 applies
        only when the schema declares none.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        schema_read = _utilities.FlextCliUtilitiesJson.json_read(schema_path)
        if schema_read.failure:
            return r[bool].from_failure(schema_read)
        schema = dict(schema_read.value)
        schema_library = flext_cli.FlextCliSchemaValidation.nodes
        validator_class = schema_library.validators.validator_for(
            schema, default=schema_library.Draft202012Validator
        )
        return u.try_(
            lambda: FlextCliUtilitiesConfig._run_validator(
                validator_class(schema), data
            ),
            catch=(schema_library.ValidationError, schema_library.SchemaError),
            op_name="schema_validate",
        )

    @staticmethod
    def _run_validator(
        validator: p.Cli.JsonSchemaValidator, data: t.JsonMapping
    ) -> bool:
        """Run the selected validator; raise on first violation, else ``True``.

        Returns:
            The resulting ``bool``.

        """
        validator.validate(dict(data))
        return True


__all__: MutableSequence[str] = ["FlextCliUtilitiesConfig"]
