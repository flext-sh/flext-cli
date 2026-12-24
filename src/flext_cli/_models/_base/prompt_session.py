"""CLI Pydantic domain models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Annotated, ClassVar

from flext_core import m, t

from flext_cli import c


class FlextCliModelsBasePromptSession:
    """Declares the prompt runtime state and authentication payload."""

    class PromptRuntimeState(m.FlexibleInternalModel):
        """Centralized runtime state for CLI prompt behavior."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(
            extra="forbid",
            validate_assignment=True,
        )

        interactive: bool = m.Field(
            default=True, description="Whether prompt interaction is enabled"
        )
        quiet: bool = m.Field(
            default=False, description="Whether prompt output is suppressed"
        )
        default_timeout: Annotated[
            int,
            m.Field(description="Default prompt timeout in seconds"),
        ] = c.Cli.PROMPT_DEFAULT_TIMEOUT

    class AuthCredentialsPayload(m.BaseModel):
        """Validated auth payload for token or username/password flows."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(
            extra="forbid",
            validate_assignment=True,
        )
        token: Annotated[
            str | None,
            m.Field(None, description="Direct authentication token", strict=True),
        ] = None
        username: Annotated[
            str,
            m.Field("", description="Authentication username", strict=True),
        ] = ""
        password: Annotated[
            str,
            m.Field("", description="Authentication password", strict=True),
        ] = ""


__all__: list[str] = ["FlextCliModelsBasePromptSession"]
