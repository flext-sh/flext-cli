# AUTO-GENERATED FILE — Regenerate with: make check
"""Source-derived structural model contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_protocols/_base/runtime_status
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_core import FlextProtocols

if TYPE_CHECKING:
    from flext_core import p


class FlextCliProtocolsBaseRuntimeStatus:
    """Own the structural contracts declared by its model source."""

    @runtime_checkable
    class RuntimeComponents(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def settings(self) -> str:
            """Settings component state."""
            ...

        @property
        def formatters(self) -> str:
            """Formatters component state."""
            ...

        @property
        def prompts(self) -> str:
            """Prompts component state."""
            ...

        @property
        def rules(self) -> str:
            """Rules component state."""
            ...

    @runtime_checkable
    class RuntimeStatus(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def status(self) -> str:
            """Overall service state."""
            ...

        @property
        def service(self) -> str:
            """Service identifier."""
            ...

        @property
        def timestamp(self) -> str:
            """Status generation timestamp."""
            ...

        @property
        def version(self) -> str:
            """CLI version."""
            ...

        @property
        def components(self) -> FlextCliProtocolsBaseRuntimeStatus.RuntimeComponents:
            """Component availability states."""
            ...

    @runtime_checkable
    class SettingsSnapshot(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def settings_dir(self) -> str:
            """Settings directory path."""
            ...

        @property
        def settings_exists(self) -> bool:
            """Whether settings directory exists."""
            ...

        @property
        def settings_readable(self) -> bool:
            """Whether settings directory is readable."""
            ...

        @property
        def settings_writable(self) -> bool:
            """Whether settings directory is writable."""
            ...

        @property
        def timestamp(self) -> str:
            """Timestamp of snapshot."""
            ...

    @runtime_checkable
    class ServiceOptions(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        structlog_options: p.StructlogOptions | None


__all__: list[str] = [
    "FlextCliProtocolsBaseRuntimeStatus",
]
