"""Behavioral tests for the public FlextCli authentication contract.

Exercises the observable behavior of ``authenticate`` / ``save_auth_token`` /
``fetch_auth_token`` / ``validate_credentials`` through
the public ``FlextCli`` facade only: return values, ``r[T]`` success/failure
outcomes, error messages, and persistence round-trips. No private attributes,
internal collaborators, or line-coverage pokes are touched.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from typing import TYPE_CHECKING

import flext_infra
import pytest

import flext_cli
import tests
from flext_cli import FlextCli
from tests import c

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliServicesAuth:
    """Public authentication behavior of the FlextCli facade."""

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def service() -> Iterator[FlextCli]:
        """Fresh facade whose global token_file is restored after each test.

        Yields:
            Each ``FlextCli``.

        """
        instance = type(flext_cli.cli)()
        # NOTE (multi-agent): flat cli_* settings (§2.6) — the auth service
        # reads the module-level ``settings`` object, so isolation mutates
        # that instance's ``cli_token_file`` and restores it afterwards.
        original_token_file = flext_cli.settings.cli_token_file
        try:
            yield instance
        finally:
            flext_cli.settings.cli_token_file = original_token_file

    @staticmethod
    def _point_token_file(path: Path) -> None:
        flext_cli.settings.cli_token_file = str(path)

    def test_authenticate_with_token_persists_and_round_trips(
        self,
        service: FlextCli,
        tmp_path: Path,
    ) -> None:
        # Arrange
        """Verify that authenticate with token persists and round trips."""
        self._point_token_file(tmp_path / "token.json")

        # Act
        credentials = {c.Cli.DICT_KEY_LOGIN_FIELD: "t" + c.ParserBooleanToken.ZERO * 9}
        authenticated = service.authenticate(credentials)

        # Assert: the supplied token is returned and reloadable verbatim.
        tests.tm.that(
            tests.tm.ok(authenticated), eq="t" + c.ParserBooleanToken.ZERO * 9
        )
        tests.tm.that(
            tests.tm.ok(service.fetch_auth_token()),
            eq="t" + c.ParserBooleanToken.ZERO * 9,
        )

    def test_authenticate_with_username_password_returns_reloadable_token(
        self,
        service: FlextCli,
        tmp_path: Path,
    ) -> None:
        # Arrange
        """Verify that authenticate with username password returns reloadable token."""
        self._point_token_file(tmp_path / "token.json")

        # Act
        authenticated = service.authenticate({
            c.Cli.DICT_KEY_USERNAME: c.ContextScope.USER,
            c.Cli.DICT_KEY_LOGIN_VALUE: "s" + c.ParserBooleanToken.ZERO * 9,
        })

        # Assert: a non-empty token is generated and persisted for reload.
        generated: str = tests.tm.ok(authenticated)
        tests.tm.that(generated, is_=str)
        tests.tm.that(generated, empty=False)
        tests.tm.that(tests.tm.ok(service.fetch_auth_token()), eq=generated)

    @pytest.mark.parametrize(
        "credentials",
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"unrelated": "value"}, id="unknown-keys"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {c.Cli.DICT_KEY_LOGIN_FIELD: "tok", "extra": "x"},
                id="token-plus-unknown-key",
            ),
        ],
    )
    def test_authenticate_rejects_malformed_credentials_payload(
        self,
        service: FlextCli,
        tmp_path: Path,
        credentials: Mapping[str, str],
    ) -> None:
        # Arrange
        """Verify that authenticate rejects malformed credentials payload."""
        self._point_token_file(tmp_path / "token.json")

        # Act
        result = service.authenticate(credentials)

        # Assert: a payload violating the credentials schema is the invalid
        # credentials contract error.
        tests.tm.fail(result)
        tests.tm.that(result.error, eq=c.Cli.ERR_INVALID_CREDENTIALS)

    @pytest.mark.parametrize(
        ("credentials", "missing_field"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                {}, "username", id="empty-payload"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {c.Cli.DICT_KEY_USERNAME: c.ContextScope.USER},
                "password",
                id="username-only",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {c.Cli.DICT_KEY_LOGIN_VALUE: "s" + c.ParserBooleanToken.ZERO * 9},
                "username",
                id="secret-only",
            ),
        ],
    )
    def test_authenticate_reports_missing_credential_field(
        self,
        service: FlextCli,
        tmp_path: Path,
        credentials: Mapping[str, str],
        missing_field: str,
    ) -> None:
        # Arrange
        """Verify that authenticate reports missing credential field."""
        self._point_token_file(tmp_path / "token.json")

        # Act
        result = service.authenticate(credentials)

        # Assert: an empty required field fails naming that field.
        tests.tm.fail(result)
        tests.tm.that((result.error or "").lower(), has=missing_field)
        tests.tm.that((result.error or "").lower(), has="empty")

    @pytest.mark.parametrize(
        "credentials",
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                {c.Cli.DICT_KEY_LOGIN_FIELD: "t" + c.ParserBooleanToken.ZERO * 9},
                id="token",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {
                    c.Cli.DICT_KEY_USERNAME: c.ContextScope.USER,
                    c.Cli.DICT_KEY_LOGIN_VALUE: "s" + c.ParserBooleanToken.ZERO * 9,
                },
                id="username-password",
            ),
        ],
    )
    def test_authenticate_fails_when_token_cannot_be_persisted(
        self,
        service: FlextCli,
        tmp_path: Path,
        credentials: Mapping[str, str],
    ) -> None:
        # Arrange: point token_file at a directory so the write cannot succeed.
        """Verify that authenticate fails when token cannot be persisted."""
        token_dir = tmp_path / "token-as-dir"
        token_dir.mkdir()
        self._point_token_file(token_dir)

        # Act
        result = service.authenticate(credentials)

        # Assert: persistence failure surfaces as a write error, not success.
        tests.tm.fail(result)
        tests.tm.that(result.error, has="json_write failed:")

    def test_save_auth_token_rejects_blank_token(
        self,
        service: FlextCli,
        tmp_path: Path,
    ) -> None:
        # Arrange
        """Verify that save auth token rejects blank token."""
        self._point_token_file(tmp_path / "token.json")

        # Act
        result = service.save_auth_token("   ")

        # Assert: blank token is rejected with an empty-field message.
        tests.tm.fail(result)
        tests.tm.that(result.error, has="token")
        tests.tm.that(result.error, has="empty")

    @staticmethod
    def test_validate_credentials_rejects_empty_password(
        service: FlextCli,
    ) -> None:
        # Act
        """Verify that validate credentials rejects empty password."""
        result = service.validate_credentials(c.ContextScope.USER, "")

        # Assert
        tests.tm.fail(result)
        tests.tm.that((result.error or "").lower(), has="password")

    def test_fetch_auth_token_fails_when_file_missing(
        self,
        service: FlextCli,
        tmp_path: Path,
    ) -> None:
        # Arrange
        """Verify that fetch auth token fails when file missing."""
        self._point_token_file(tmp_path / "missing-token.json")

        # Act
        result = service.fetch_auth_token()

        # Assert
        tests.tm.fail(result)
        tests.tm.that((result.error or "").lower(), has="load")

    def test_fetch_auth_token_fails_when_path_is_directory(
        self,
        service: FlextCli,
        tmp_path: Path,
    ) -> None:
        # Arrange
        """Verify that fetch auth token fails when path is directory."""
        token_dir = tmp_path / "read-as-dir"
        token_dir.mkdir()
        self._point_token_file(token_dir)

        # Act
        result = service.fetch_auth_token()

        # Assert
        tests.tm.fail(result)
        tests.tm.that((result.error or "").lower(), has="load")
