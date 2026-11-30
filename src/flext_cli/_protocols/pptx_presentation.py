# AUTO-GENERATED FILE — Regenerate with: make check
"""Source-derived structural model contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_protocols/pptx_presentation
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_core import FlextProtocols

from flext_cli._protocols._base import FlextCliProtocolsBaseFlextclimodelsbasePart05

if TYPE_CHECKING:
    from flext_cli import t


class FlextCliProtocolsPptxPresentation:
    """Own the structural contracts declared by its model source."""

    @runtime_checkable
    class PptxSlidePlan(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def title(self) -> str:
            """Slide title."""
            ...

    @runtime_checkable
    class PptxPresentationPlan(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def slides(self) -> tuple[FlextCliProtocolsPptxPresentation.PptxSlidePlan, ...]:
            """Presentation slides."""
            ...

        @property
        def core_properties(self) -> t.JsonMapping:
            """Core document properties."""
            ...

    @runtime_checkable
    class PptxRenderRequest(
        FlextCliProtocolsBaseFlextclimodelsbasePart05.OfficeRenderRequest, Protocol
    ):
        """Structural data contract projected from the owning model."""

        @property
        def plan(self) -> FlextCliProtocolsPptxPresentation.PptxPresentationPlan:
            """Validated presentation plan."""
            ...

    @runtime_checkable
    class PptxRenderResult(
        FlextCliProtocolsBaseFlextclimodelsbasePart05.OfficeRenderResult, Protocol
    ):
        """Structural data contract projected from the owning model."""

        @property
        def plan(self) -> FlextCliProtocolsPptxPresentation.PptxPresentationPlan:
            """Exact source plan."""
            ...


__all__: list[str] = [
    "FlextCliProtocolsPptxPresentation",
]
