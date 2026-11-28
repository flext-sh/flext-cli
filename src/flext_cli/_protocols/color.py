# AUTO-GENERATED FILE — Regenerate with: make check
"""Source-derived structural model contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_protocols/color
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Literal, Protocol, runtime_checkable

from flext_core import FlextProtocols


class FlextCliProtocolsColor:
    """Own the structural contracts declared by its model source."""

    @runtime_checkable
    class RgbColor(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def kind(self) -> Literal["rgb"]:
            """Color kind."""
            ...

        @property
        def value(self) -> str:
            """RGB or ARGB value."""
            ...

        @property
        def tint(self) -> float:
            """Color tint."""
            ...

    @runtime_checkable
    class ThemeColor(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def kind(self) -> Literal["theme"]:
            """Color kind."""
            ...

        @property
        def value(self) -> int:
            """Theme color value."""
            ...

        @property
        def tint(self) -> float:
            """Color tint."""
            ...

    @runtime_checkable
    class AutomaticColor(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def kind(self) -> Literal["auto"]:
            """Color kind."""
            ...

        @property
        def tint(self) -> float:
            """Color tint."""
            ...


__all__: list[str] = [
    "FlextCliProtocolsColor",
]
