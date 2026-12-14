"""FLEXT CLI - Auth Abstraction Layer.

This is the ONLY file in the entire FLEXT ecosystem allowed to import Typer/Click.
All CLI framework functionality is exposed through this unified interface.

Implementation: Uses Typer as the backend framework. Since Typer is built on Click,
it generates Click-compatible commands internally.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import secrets
from collections.abc import MutableSequence
from typing import TYPE_CHECKING

import flext_cli
from flext_cli import p, s, services

if TYPE_CHECKING:
    from collections.abc import Mapping


class FlextCliAuth(s[p.Cli.RuntimeStatus]):
    """Unified Typer/Click abstraction marker for the FLEXT CLI ecosystem.

    Container and logger are provided by x via MRO.
    """

    @staticmethod
    def validate_credentials(username: str, password: str) -> p.Result[bool]:
        """Validate direct username/password credentials.

        Args:
            username: Username to validate.
            password: Password paired with the username.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        return flext_cli.u.Cli.auth_validate_credentials(username, password)

    @staticmethod
    def save_auth_token(token: str) -> p.Result[bool]:
        """Persist an authentication token using the public file facade.

        Args:
            token: Authentication token to persist.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        if not token.strip():
            return flext_cli.r[bool].fail(
                flext_cli.c.Cli.VALIDATION_MSG_FIELD_CANNOT_BE_EMPTY.format(
                    field_name="token"
                ),
            )
        token_file_path = flext_cli.u.Cli.auth_token_file_path(
            flext_cli.settings.cli_token_file
        )
        return services.FlextCliFileTools.write_json_file(
            token_file_path,
            {flext_cli.c.Cli.DICT_KEY_LOGIN_FIELD: token},
        )

    @staticmethod
    def fetch_auth_token() -> p.Result[str]:
        """Load the persisted authentication token from the configured token file.

        Returns:
            The resulting ``p.Result[str]``.

        """
        token_file_path = flext_cli.u.Cli.auth_token_file_path(
            flext_cli.settings.cli_token_file
        )
        return services.FlextCliFileTools.read_json_file(token_file_path).flat_map(
            flext_cli.u.Cli.auth_extract_token,
        )

    def authenticate(self, credentials: Mapping[str, str]) -> p.Result[str]:
        """Authenticate with a token or username/password and persist the token.

        Args:
            credentials: Mapping holding a token or username/password pair.

        Returns:
            The resulting ``p.Result[str]``.

        """
        try:
            payload = flext_cli.m.Cli.AuthCredentialsPayload.model_validate(credentials)
        except flext_cli.c.ValidationError:
            return flext_cli.r[str].fail(flext_cli.c.Cli.ERR_INVALID_CREDENTIALS)
        return self._resolve_token(payload).flat_map(self._persist_token)

    def _resolve_token(self, payload: p.Cli.AuthCredentialsPayload) -> p.Result[str]:
        if payload.token:
            return flext_cli.r[str].ok(payload.token)
        return (
            self
            .validate_credentials(payload.username, payload.password)
            .map_error(lambda err: err or flext_cli.c.Cli.ERR_INVALID_CREDENTIALS)
            .map(lambda _ok: secrets.token_urlsafe(32))
        )

    def _persist_token(self, token: str) -> p.Result[str]:
        return (
            self
            .save_auth_token(token)
            .map_error(
                lambda err: (
                    err
                    or flext_cli.c.Cli.ERR_AUTH_SAVE_FAILED.format(
                        error=flext_cli.c.Cli.ERR_UNKNOWN_ERROR
                    )
                ),
            )
            .map(lambda _ok: token)
        )


__all__: MutableSequence[str] = ["FlextCliAuth"]
