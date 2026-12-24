# AUTO-GENERATED FILE — Regenerate with: make check
"""Source-derived structural model contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_protocols/_base/prompt_session
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from flext_core import FlextProtocols


class FlextCliProtocolsBasePromptSession:
    """Own the structural contracts declared by its model source."""

    @runtime_checkable
    class PromptRuntimeState(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        interactive: bool
        quiet: bool
        default_timeout: int

    @runtime_checkable
    class AuthCredentialsPayload(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        token: str | None
        username: str
        password: str


__all__: list[str] = [
    "FlextCliProtocolsBasePromptSession",
]
