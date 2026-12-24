# AUTO-GENERATED FILE — Regenerate with: make check
"""Source-derived structural model contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_protocols/_base/office_render
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from flext_core import FlextProtocols


class FlextCliProtocolsBaseOfficeRender:
    """Own the structural contracts declared by its model source."""

    @runtime_checkable
    class OfficeRenderRequest(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def template(self) -> bytes | None:
            """Formatting template bytes."""
            ...

    @runtime_checkable
    class OfficeRenderResult(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def content(self) -> bytes:
            """Rendered office document bytes."""
            ...


__all__: list[str] = [
    "FlextCliProtocolsBaseOfficeRender",
]
