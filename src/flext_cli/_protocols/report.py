# AUTO-GENERATED FILE — Regenerate with: make check
"""Source-derived structural model contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_protocols/report
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Literal, Protocol, runtime_checkable

from flext_core import FlextProtocols


class FlextCliProtocolsReport:
    """Own the structural contracts declared by its model source."""

    @runtime_checkable
    class _Normalized(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

    @runtime_checkable
    class ReportItem(_Normalized, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def item(self) -> str:
            """Item label."""
            ...

        @property
        def status(self) -> Literal["ok", "warn", "fail", "info"]:
            """Structural member projected from the owning model."""
            ...

        @property
        def evidence(self) -> str:
            """Evidence, one line."""
            ...

    @runtime_checkable
    class ReportSection(_Normalized, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def name(self) -> str:
            """Section name."""
            ...

        @property
        def items(self) -> tuple[FlextCliProtocolsReport.ReportItem, ...]:
            """Measured items."""
            ...

    @runtime_checkable
    class Report(_Normalized, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def title(self) -> str:
            """Report title."""
            ...

        @property
        def status(self) -> Literal["ok", "warn", "fail"]:
            """Structural member projected from the owning model."""
            ...

        @property
        def summary(self) -> str:
            """Optional one-line summary."""
            ...

        @property
        def sections(self) -> tuple[FlextCliProtocolsReport.ReportSection, ...]:
            """Measured sections."""
            ...


__all__: list[str] = [
    "FlextCliProtocolsReport",
]
