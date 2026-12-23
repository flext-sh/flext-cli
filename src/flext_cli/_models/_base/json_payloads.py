"""CLI Pydantic domain models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Annotated, ClassVar

from flext_core import m

from flext_cli import c, t


class FlextCliModelsBaseJsonPayloads:
    """Declares JSON and display payloads."""

    class TypedExtract(m.BaseModel):
        """Single contract for typed value extraction (str | bool | dict)."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(extra="forbid")
        type_kind: Annotated[t.Cli.TypeKind, m.Field(description="Requested type")]
        value: Annotated[
            t.JsonValue | None,
            m.Field(description="Value to extract and coerce"),
        ] = None
        default: Annotated[
            t.JsonValue | None,
            m.Field(description="Fallback value when extraction fails"),
        ] = None

    class JsonWriteOptions(m.BaseModel):
        """Options for JSON file write operations."""

        indent: int = m.Field(
            default=2,
            description="JSON indentation level",
            validate_default=True,
        )
        sort_keys: bool = m.Field(
            default=False,
            description="Sort JSON keys",
            validate_default=True,
        )
        ensure_ascii: bool = m.Field(
            default=False,
            description="Escape non-ASCII chars",
            validate_default=True,
        )
        durability: c.Cli.WriteDurability = m.Field(
            default=c.Cli.WriteDurability.DURABLE,
            description="Caller-declared durability; SCRATCH skips every fsync",
            validate_default=True,
        )

    class DisplayData(m.BaseModel):
        """Key-value display data — Pydantic v2 contract. Use m.Cli.DisplayData."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(
            extra="forbid",
            validate_assignment=True,
        )
        data: Annotated[
            t.JsonMapping,
            m.Field(
                description="Field-value pairs for display",
            ),
        ] = m.Field(default_factory=lambda: c.Cli.EMPTY_JSON_MAPPING)

        @m.model_serializer
        def _serialize(self) -> t.JsonMapping:
            """Serialize the wrapper as its display payload.

            Returns:
                The resulting ``t.JsonMapping``.

            """
            return dict(self.data)

    class LoadedConfig(m.BaseModel):
        """Loaded config wrapper — Pydantic v2 contract. Use m.Cli.LoadedConfig."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(
            extra="forbid",
            validate_assignment=True,
        )
        content: Annotated[
            t.JsonMapping,
            m.Field(
                description="Loaded configuration content (dict or other JSON value)",
            ),
        ]

    class CliNormalizedJson(m.RootModel[t.JsonValue]):
        """Normalize raw JSON value with flat JSON serialization semantics.

        ``RootModel`` provides positional construction (``CliNormalizedJson(value)``)
        and root-level serialization natively — no custom ``__init__`` or
        ``model_serializer`` required.
        """

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(frozen=True)
        root: Annotated[
            t.JsonValue,
            m.Field(description="Normalized JSON-compatible value"),
        ]

    class NormalizedJsonList(m.BaseModel):
        """Resolve normalized JSON to dict with defaults — m.Cli.NormalizedJsonList."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(
            extra="forbid",
            validate_assignment=True,
        )
        value: Annotated[
            t.JsonValue, m.Field(description="The normalized JSON value")
        ] = m.Field(default_factory=dict)
        default: Annotated[
            t.JsonMapping,
            m.Field(
                description="Default mapping if value is not a dict",
            ),
        ] = m.Field(default_factory=lambda: c.Cli.EMPTY_JSON_MAPPING)

        @property
        def resolved(self) -> t.JsonMapping:
            """Resolve value to dict or return default."""
            if isinstance(self.value, Mapping):
                return self.value
            return self.default

    class SuccessSummaryDetails(m.RootModel[Mapping[str, str]]):
        """Key-value success summary details. Use m.Cli.SuccessSummaryDetails."""

        root: Mapping[str, str]


__all__: list[str] = ["FlextCliModelsBaseJsonPayloads"]
