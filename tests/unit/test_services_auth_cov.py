"""Behavioral contract tests for services/auth.py (FlextCliAuth).

Exercises the public ``FlextCliAuth`` contract only: r[T] outcomes,
persisted-token roundtrips, generated-token invariants, and error paths.
The token file is isolated per test by pointing the canonical settings
singleton's ``cli_token_file`` at ``tmp_path`` and restoring the original
value afterwards — no shared/global state leaks between tests.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from typing import TYPE_CHECKING

import flext_infra
import pytest

import flext_cli
import tests
from flext_cli.services import FlextCliAuth
from tests import c

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliServicesAuthCov:
    """Behavioral tests for the FlextCliAuth authentication service."""

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def token_file(tmp_path: Path) -> Iterator[Path]:
        """Isolate the auth token file inside the test's tmp dir.

        Yields:
            Each ``Path``.

        """
        path = tmp_path / "auth_token.json"
        # NOTE (multi-agent): the auth service reads the module-level
        # ``settings`` object directly, so isolation must mutate that very
        # instance (update_global would only replace the class singleton,
        # which the service never re-reads); the original value is restored.
        original_token_file = flext_cli.settings.cli_token_file
        flext_cli.settings.cli_token_file = str(path)
        try:
            yield path
        finally:
            flext_cli.settings.cli_token_file = original_token_file

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def auth(token_file: Path) -> FlextCliAuth:
        """Fresh auth service bound to the isolated token file.

        Returns:
            The resulting ``FlextCliAuth``.

        """
        tests.tm.that(str(token_file), eq=flext_cli.settings.cli_token_file)
        return FlextCliAuth()

    # ── validate_credentials ──────────────────────────────────────────

    @staticmethod
    @pytest.mark.parametrize(
        ("username", "password", "expect_ok"),
        c.Tests.AUTH_CRED_CASES,
    )
    def test_validate_credentials_reports_success_per_case(
        auth: FlextCliAuth,
        username: str,
        password: str,
        *,
        expect_ok: bool,
    ) -> None:
        """Verify that validate credentials reports success per case."""
        result = auth.validate_credentials(username, password)

        tests.tm.ok(result.success is expect_ok)
        if expect_ok:
            tests.tm.that(result.value, empty=False)
        else:
            tests.tm.that(result.error, empty=False)

    @staticmethod
    @pytest.mark.parametrize(
        ("username", "password", "message_fragment"),
        [
            ("", "secret", "Username"),
            ("   ", "secret", "Username"),
            ("admin", "", "Password"),
            ("admin", "   ", "Password"),
        ],
    )
    def test_validate_credentials_failure_names_the_missing_field(
        auth: FlextCliAuth,
        username: str,
        password: str,
        message_fragment: str,
    ) -> None:
        """Verify that validate credentials failure names the missing field."""
        result = auth.validate_credentials(username, password)

        tests.tm.fail(result)
        tests.tm.that((result.error or ""), has=message_fragment)

    # ── save_auth_token / fetch_auth_token roundtrip ──────────────────

    @staticmethod
    def test_save_then_fetch_returns_persisted_token(
        auth: FlextCliAuth,
    ) -> None:
        """Verify that save then fetch returns persisted token."""
        save_result = auth.save_auth_token("valid-token-abc123")

        tests.tm.ok(save_result)

        fetch_result = auth.fetch_auth_token()

        tests.tm.ok(fetch_result, eq="valid-token-abc123")

    @staticmethod
    def test_save_overwrites_previous_token(auth: FlextCliAuth) -> None:
        """Verify that save overwrites previous token."""
        tests.tm.ok(auth.save_auth_token("first-token"))
        tests.tm.ok(auth.save_auth_token("second-token"))

        tests.tm.that(auth.fetch_auth_token().value, eq="second-token")

    @staticmethod
    @pytest.mark.parametrize("token", ["", "   ", "\t\n"])
    def test_save_auth_token_rejects_blank_token(
        auth: FlextCliAuth,
        token: str,
    ) -> None:
        """Verify that save auth token rejects blank token."""
        result = auth.save_auth_token(token)

        tests.tm.fail(result)
        tests.tm.that((result.error or "").lower(), has="token")

    @staticmethod
    def test_blank_save_does_not_create_token_file(
        auth: FlextCliAuth,
        token_file: Path,
    ) -> None:
        """Verify that blank save does not create token file."""
        auth.save_auth_token("")

        tests.tm.fail(token_file.exists())

    @staticmethod
    def test_fetch_without_saved_token_fails(
        auth: FlextCliAuth,
        token_file: Path,
    ) -> None:
        """Verify that fetch without saved token fails."""
        tests.tm.fail(token_file.exists())

        result = auth.fetch_auth_token()

        tests.tm.fail(result)
        tests.tm.that(result.error, empty=False)

    # ── authenticate ──────────────────────────────────────────────────

    @staticmethod
    def test_authenticate_with_direct_token_returns_and_persists_it(
        auth: FlextCliAuth,
    ) -> None:
        """Verify that authenticate with direct token returns and persists it."""
        credentials = {c.Cli.DICT_KEY_LOGIN_FIELD: "t" + "2" * 12}

        result = auth.authenticate(credentials)

        tests.tm.ok(result)
        tests.tm.that(result.value, eq="t" + "2" * 12)
        tests.tm.that(auth.fetch_auth_token().value, eq="t" + "2" * 12)

    @staticmethod
    def test_authenticate_with_valid_credentials_generates_persisted_token(
        auth: FlextCliAuth,
    ) -> None:
        """Verify that authenticate with valid credentials generates persisted token."""
        credentials = {
            c.Cli.DICT_KEY_USERNAME: "admin",
            c.Cli.DICT_KEY_LOGIN_VALUE: f"pw-{len('admin')}-auth",
        }

        result = auth.authenticate(credentials)

        tests.tm.ok(result)
        generated = result.value
        tests.tm.that(generated, is_=str)
        tests.tm.that(generated, empty=False)
        # The generated token is the one persisted and later fetchable.
        tests.tm.that(auth.fetch_auth_token().value, eq=generated)

    @staticmethod
    @pytest.mark.parametrize(
        "credentials",
        [
            {},
            {c.Cli.DICT_KEY_USERNAME: "", c.Cli.DICT_KEY_LOGIN_VALUE: ""},
            {c.Cli.DICT_KEY_USERNAME: "admin", c.Cli.DICT_KEY_LOGIN_VALUE: ""},
            {c.Cli.DICT_KEY_USERNAME: "   ", c.Cli.DICT_KEY_LOGIN_VALUE: "pw"},
        ],
    )
    def test_authenticate_rejects_incomplete_credentials(
        auth: FlextCliAuth, credentials: Mapping[str, str]
    ) -> None:
        """Verify that authenticate rejects incomplete credentials."""
        result = auth.authenticate(credentials)

        tests.tm.fail(result)
        tests.tm.that(result.error, empty=False)

    @staticmethod
    def test_authenticate_failure_does_not_persist_token(
        auth: FlextCliAuth,
        token_file: Path,
    ) -> None:
        """Verify that authenticate failure does not persist token."""
        auth.authenticate({})

        tests.tm.fail(token_file.exists())
