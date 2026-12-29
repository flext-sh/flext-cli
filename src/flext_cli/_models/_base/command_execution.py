"""CLI Pydantic domain models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Annotated, ClassVar

from flext_core import m

from flext_cli import c, t


class FlextCliModelsBaseCommandExecution:
    """Declares process inputs, outcomes and command output envelopes."""

    class ProcessOutcome(m.Value):
        """Causal completion state for one fully reaped process."""

        raw_return_code: Annotated[
            int,
            m.Field(description="Raw operating-system process return code"),
        ]
        timed_out: Annotated[
            bool,
            m.Field(description="Whether the process deadline expired"),
        ]
        forwarded_signal: Annotated[
            int | None,
            m.Field(description="First operator signal forwarded to the process"),
        ]

    class CommandOutputEnvelope(m.Value):
        """Causal envelope shared by textual and byte-exact command payloads."""

        outcome: Annotated[
            FlextCliModelsBaseCommandExecution.ProcessOutcome,
            m.Field(description="Causal process completion state"),
        ]
        duration: Annotated[
            t.NonNegativeFloat,
            m.Field(0.0, description="Duration in seconds"),
        ] = 0.0

        @property
        def exit_code(self) -> int:
            """Expose the process return code without duplicating stored state."""
            return self.outcome.raw_return_code

    class CommandOutput(CommandOutputEnvelope):
        """Text or byte-exact external command payload. Use m.Cli.CommandOutput."""

        stdout: Annotated[
            str,
            t.StringConstraints(strip_whitespace=False),
            m.Field("", description="Captured standard output"),
        ] = ""
        stderr: Annotated[
            str,
            t.StringConstraints(strip_whitespace=False),
            m.Field("", description="Captured standard error"),
        ] = ""
        stdout_bytes: Annotated[
            bytes,
            m.Field(b"", description="Byte-exact standard output (BYTES output)"),
        ] = b""
        stderr_bytes: Annotated[
            bytes,
            m.Field(b"", description="Byte-exact standard error (BYTES output)"),
        ] = b""

    class CommandBytesOutput(CommandOutputEnvelope):
        """Byte-exact external command payload. Use m.Cli.CommandBytesOutput."""

        stdout: Annotated[
            bytes,
            m.Field(b"", description="Captured standard output as raw bytes"),
        ] = b""
        stderr: Annotated[
            bytes,
            m.Field(b"", description="Captured standard error as raw bytes"),
        ] = b""

    class ProcessDeadline(m.Value):
        """Absolute monotonic process deadline. Use m.Cli.ProcessDeadline."""

        expires_at_monotonic: Annotated[
            t.PositiveFloat,
            m.Field(description="Absolute time.monotonic expiry in seconds"),
        ]
        termination_grace_seconds: Annotated[
            t.PositiveFloat,
            m.Field(description="Reserved graceful termination and drain budget"),
        ]

    class ProcessEnvironmentSpec(m.BaseModel):
        """Validated process environment contract for runtime command execution."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(extra="forbid", frozen=True)
        base_env: Annotated[
            Mapping[str, str],
            m.Field(
                description="Base environment inherited from the current process",
            ),
        ] = m.Field(default_factory=lambda: c.Cli.EMPTY_STR_MAPPING)
        overrides: Annotated[
            Mapping[str, str],
            m.Field(
                description="Explicit environment overrides for the child process",
            ),
        ] = m.Field(default_factory=lambda: c.Cli.EMPTY_STR_MAPPING)
        remove_keys: Annotated[
            Sequence[str],
            m.Field(
                description="Environment keys removed before applying overrides",
            ),
        ] = m.Field(default_factory=tuple)

        @m.computed_field
        @property
        def resolved(self) -> dict[str, str]:
            """Resolved environment mapping after removals and overrides."""
            return self.resolve()

        def resolve(self) -> dict[str, str]:
            """Type-safe accessor for the computed environment mapping.

            Returns:
                The resulting ``dict[str, str]``.

            """
            remove_keys = frozenset(self.remove_keys)
            resolved = {
                key: value
                for key, value in self.base_env.items()
                if key not in remove_keys
            }
            resolved.update({
                key: value
                for key, value in self.overrides.items()
                if key not in remove_keys
            })
            return resolved


__all__: list[str] = ["FlextCliModelsBaseCommandExecution"]
