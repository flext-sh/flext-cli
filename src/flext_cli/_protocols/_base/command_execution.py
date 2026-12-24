# AUTO-GENERATED FILE — Regenerate with: make check
"""Source-derived structural model contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_protocols/_base/command_execution
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_core import FlextProtocols

if TYPE_CHECKING:
    from flext_cli import t


class FlextCliProtocolsBaseCommandExecution:
    """Own the structural contracts declared by its model source."""

    @runtime_checkable
    class ProcessOutcome(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def raw_return_code(self) -> int:
            """Raw operating-system process return code."""
            ...

        @property
        def timed_out(self) -> bool:
            """Whether the process deadline expired."""
            ...

        @property
        def forwarded_signal(self) -> int | None:
            """First operator signal forwarded to the process."""
            ...

    @runtime_checkable
    class CommandOutputEnvelope(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def outcome(self) -> FlextCliProtocolsBaseCommandExecution.ProcessOutcome:
            """Causal process completion state."""
            ...

        @property
        def duration(self) -> t.NonNegativeFloat:
            """Duration in seconds."""
            ...

        @property
        def exit_code(self) -> int:
            """Expose the process return code without duplicating stored state."""
            ...

    @runtime_checkable
    class CommandOutput(CommandOutputEnvelope, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def stdout(self) -> str:
            """Captured standard output."""
            ...

        @property
        def stderr(self) -> str:
            """Captured standard error."""
            ...

        @property
        def stdout_bytes(self) -> bytes:
            """Byte-exact standard output (BYTES output)."""
            ...

        @property
        def stderr_bytes(self) -> bytes:
            """Byte-exact standard error (BYTES output)."""
            ...

    @runtime_checkable
    class CommandBytesOutput(CommandOutputEnvelope, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def stdout(self) -> bytes:
            """Captured standard output as raw bytes."""
            ...

        @property
        def stderr(self) -> bytes:
            """Captured standard error as raw bytes."""
            ...

    @runtime_checkable
    class ProcessDeadline(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def expires_at_monotonic(self) -> t.PositiveFloat:
            """Absolute time.monotonic expiry in seconds."""
            ...

        @property
        def termination_grace_seconds(self) -> t.PositiveFloat:
            """Reserved graceful termination and drain budget."""
            ...

    @runtime_checkable
    class ProcessEnvironmentSpec(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def base_env(self) -> Mapping[str, str]:
            """Base environment inherited from the current process."""
            ...

        @property
        def overrides(self) -> Mapping[str, str]:
            """Explicit environment overrides for the child process."""
            ...

        @property
        def remove_keys(self) -> Sequence[str]:
            """Environment keys removed before applying overrides."""
            ...

        @property
        def resolved(self) -> dict[str, str]:
            """Resolved environment mapping after removals and overrides."""
            ...

        def resolve(self) -> dict[str, str]:
            """Type-safe accessor for the computed environment mapping."""
            ...


__all__: list[str] = [
    "FlextCliProtocolsBaseCommandExecution",
]
