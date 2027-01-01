"""CLI auth helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import secrets
from collections.abc import Mapping, MutableSequence
from pathlib import Path
from typing import TYPE_CHECKING

from flext_cli import c, m, r, settings

if TYPE_CHECKING:
    from flext_cli import p, t


class FlextCliUtilitiesAuthCredentials:
    """Authentication utility helpers for services and commands."""

    @staticmethod
    def auth_token_file_path(token_file: str | None) -> Path:
        """Resolve configured token file path with canonical default.

        Returns:
            The resulting ``Path``.

        """
        if isinstance(token_file, str) and token_file.strip():
            return Path(token_file)
        return settings.state_dir / c.Cli.AUTH_CREDENTIAL_FILE_NAME

    @staticmethod
    def auth_validate_credentials(username: str, password: str) -> p.Result[bool]:
        """Validate direct username/password credentials.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        for label, value in zip(
            c.Cli.AUTH_CREDENTIAL_LABELS, (username, password), strict=True
        ):
            if not value.strip():
                return r[bool].fail(
                    c.Cli.VALIDATION_MSG_FIELD_CANNOT_BE_EMPTY.format(field_name=label),
                )
        return r[bool].ok(value=True)

    @staticmethod
    def auth_generate_token() -> str:
        """Generate a URL-safe token.

        Returns:
            A token with the configured entropy.

        """
        return secrets.token_urlsafe(c.Cli.AUTH_TOKEN_BYTES)

    @staticmethod
    def auth_extract_token(payload: t.JsonValue) -> p.Result[str]:
        """Extract auth token from JSON payload mapping.

        Returns:
            The resulting ``p.Result[str]``.

        """
        if not isinstance(payload, Mapping):
            return r[str].fail(c.Cli.ERR_AUTH_FILE_MAPPING)
        try:
            token_payload = m.Cli.AuthCredentialsPayload.model_validate(payload)
        except c.ValidationError:
            return r[str].fail(c.Cli.ERR_AUTH_FILE_INVALID)
        if not token_payload.token:
            return r[str].fail(c.Cli.ERR_AUTH_FILE_INVALID)
        return r[str].ok(token_payload.token)


__all__: MutableSequence[str] = ["FlextCliUtilitiesAuthCredentials"]
