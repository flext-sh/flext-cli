"""Coordinate credential validation and token storage.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence
from typing import TYPE_CHECKING

from flext_cli import c, m, p, r, s, settings, u

if TYPE_CHECKING:
    from collections.abc import Mapping


class FlextCliAuth(s[p.Cli.RuntimeStatus]):
    """Orchestrate the credential and file operations exposed by the CLI facade."""

    @staticmethod
    def validate_credentials(username: str, password: str) -> p.Result[bool]:
        """Validate direct username/password credentials.

        Args:
            username: Username to validate.
            password: Password paired with the username.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        return u.Cli.auth_validate_credentials(username, password)

    @staticmethod
    def save_auth_token(token: str) -> p.Result[bool]:
        """Persist an authentication token using the public file facade.

        Args:
            token: Authentication token to persist.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        if not token.strip():
            return r[bool].fail(
                c.Cli.VALIDATION_MSG_FIELD_CANNOT_BE_EMPTY.format(
                    field_name=c.Cli.DICT_KEY_LOGIN_FIELD,
                ),
            )
        token_file_path = u.Cli.auth_token_file_path(settings.cli_token_file)
        return u.Cli.json_write(
            token_file_path,
            {c.Cli.DICT_KEY_LOGIN_FIELD: token},
        )

    @staticmethod
    def fetch_auth_token() -> p.Result[str]:
        """Load the persisted authentication token from the configured token file.

        Returns:
            The resulting ``p.Result[str]``.

        """
        token_file_path = u.Cli.auth_token_file_path(settings.cli_token_file)
        return u.Cli.files_read_json(token_file_path).flat_map(
            u.Cli.auth_extract_token,
        )

    def authenticate(self, credentials: Mapping[str, str]) -> p.Result[str]:
        """Authenticate with a token or username/password and persist the token.

        Args:
            credentials: Mapping holding a token or username/password pair.

        Returns:
            The resulting ``p.Result[str]``.

        """
        try:
            payload = m.Cli.AuthCredentialsPayload.model_validate(credentials)
        except c.ValidationError:
            return r[str].fail(c.Cli.ERR_INVALID_CREDENTIALS)
        return self._resolve_token(payload).flat_map(self._persist_token)

    def _resolve_token(self, payload: p.Cli.AuthCredentialsPayload) -> p.Result[str]:
        if payload.token:
            return r[str].ok(payload.token)
        return (
            self
            .validate_credentials(payload.username, payload.password)
            .map_error(lambda err: err or c.Cli.ERR_INVALID_CREDENTIALS)
            .map(lambda _ok: u.Cli.auth_generate_token())
        )

    def _persist_token(self, token: str) -> p.Result[str]:
        return (
            self
            .save_auth_token(token)
            .map_error(
                lambda err: (
                    err
                    or c.Cli.ERR_AUTH_SAVE_FAILED.format(error=c.Cli.ERR_UNKNOWN_ERROR)
                ),
            )
            .map(lambda _ok: token)
        )


__all__: MutableSequence[str] = ["FlextCliAuth"]
