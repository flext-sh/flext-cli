"""Config-domain protocols part (composed into ``p.Cli`` via MRO).

Structural, field-level protocols for the validated config domains — never
model classes, never ``Any``/``object``. No runtime project imports; importable
by ``c``/``t``/``p``/``m``/``u`` without creating a cycle (foundation purity).

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_core import FlextProtocols

if TYPE_CHECKING:
    from flext_cli import t


class FlextCliProtocolsConfig:
    """Config-domain protocol namespace (structural types; no project imports)."""

    @runtime_checkable
    class Cli(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def name(self) -> str:
            """Configured CLI application name."""
            ...

        @property
        def version(self) -> str:
            """Configured CLI application version."""
            ...

    @runtime_checkable
    class ProcessIsolation(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def compiler_resource_parts(self) -> tuple[str, ...]:
            """Exact relative parts elected in the declared distribution RECORD."""
            ...

        @property
        def denied_syscalls(self) -> tuple[t.Cli.DeniedSyscallName, ...]:
            """Symbolic native network and io_uring denials."""
            ...


__all__: list[str] = ["FlextCliProtocolsConfig"]
