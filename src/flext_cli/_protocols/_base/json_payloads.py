# AUTO-GENERATED FILE — Regenerate with: make check
"""Source-derived structural model contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_protocols/_base/json_payloads
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_core import FlextProtocols

if TYPE_CHECKING:
    from flext_cli import c, t


class FlextCliProtocolsBaseJsonPayloads:
    """Own the structural contracts declared by its model source."""

    @runtime_checkable
    class TypedExtract(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        type_kind: t.Cli.TypeKind
        value: t.JsonValue | None
        default: t.JsonValue | None

    @runtime_checkable
    class JsonWriteOptions(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        indent: int
        sort_keys: bool
        ensure_ascii: bool
        durability: c.Cli.WriteDurability

    @runtime_checkable
    class DisplayData(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        data: t.JsonMapping

    @runtime_checkable
    class LoadedConfig(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        content: t.JsonMapping

    @runtime_checkable
    class CliNormalizedJson(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def root(self) -> t.JsonValue:
            """Structural member projected from the owning model."""
            ...

    @runtime_checkable
    class NormalizedJsonList(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        value: t.JsonValue
        default: t.JsonMapping

        @property
        def resolved(self) -> t.JsonMapping:
            """Resolve value to dict or return default."""
            ...

    @runtime_checkable
    class SuccessSummaryDetails(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        root: Mapping[str, str]


__all__: list[str] = [
    "FlextCliProtocolsBaseJsonPayloads",
]
