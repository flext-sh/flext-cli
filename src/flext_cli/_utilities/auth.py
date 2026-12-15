"""CLI auth helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, MutableSequence
from pathlib import Path
from typing import TYPE_CHECKING

from flext_core import r

import flext_cli

if TYPE_CHECKING:
    from flext_cli import p, t


class FlextCliUtilitiesAuth:
    """Authentication utility helpers for services and commands."""

    @staticmethod
    def auth_token_file_path(token_file: str | None) -> Path:
        """Resolve configured token file path with canonical default.

        Returns:
            The resulting ``Path``.

        """
        if isinstance(token_file, str) and token_file.strip():
            return Path(token_file)
        return flext_cli.settings.state_dir / flext_cli.c.Cli.AUTH_CREDENTIAL_FILE_NAME

    @staticmethod
    def auth_validate_credentials(username: str, password: str) -> p.Result[bool]:
        """Validate direct username/password credentials.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        if not username.strip():
            return r[bool].fail("Username cannot be empty")
        if not password.strip():
            return r[bool].fail("Password cannot be empty")
        return r[bool].ok(value=True)

    @staticmethod
    def auth_extract_token(payload: t.JsonValue) -> p.Result[str]:
        """Extract auth token from JSON payload mapping.

        Returns:
            The resulting ``p.Result[str]``.

        """
        if not isinstance(payload, Mapping):
            return r[str].fail("Token file must contain a mapping")
        try:
            token_payload = flext_cli.m.Cli.AuthCredentialsPayload.model_validate(
                payload
            )
        except flext_cli.c.ValidationError:
            return r[str].fail("Token file does not contain a valid token")
        if not token_payload.token:
            return r[str].fail("Token file does not contain a valid token")
        return r[str].ok(token_payload.token)


__all__: MutableSequence[str] = ["FlextCliUtilitiesAuth"]
