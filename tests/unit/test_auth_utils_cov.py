"""Behavioral tests for the ``u.Cli`` auth helpers.

Contract under test (``flext_cli._utilities.auth.FlextCliUtilitiesAuth``):
- ``auth_token_file_path`` — resolve a token file path, defaulting to the
  canonical ``<state_dir>/auth_token.json`` (XDG state) when no usable path is supplied.
- ``auth_validate_credentials`` — return a successful ``r[bool]`` only when
  both username and password carry non-blank content.
- ``auth_extract_token`` — return the token string from a JSON mapping, failing
  for non-mappings and for payloads without a usable token.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import pytest

import flext_cli
import tests
from tests import c, t


class TestsFlextCliAuthUtilsCov:
    """Behavioral contract for the ``u.Cli`` authentication helpers."""

    # ── auth_token_file_path ──────────────────────────────────────────

    @staticmethod
    def _canonical_default() -> Path:
        return flext_cli.settings.state_dir / c.Cli.AUTH_CREDENTIAL_FILE_NAME

    @pytest.mark.parametrize("token_file", [None, "", "   ", "\t\n"])
    def test_token_file_path_defaults_to_canonical_when_blank(
        self,
        token_file: str | None,
    ) -> None:
        # Arrange / Act
        """Verify that token file path defaults to canonical when blank."""
        path = tests.u.Cli.auth_token_file_path(token_file)

        # Assert — blank/absent input yields the documented default location
        tests.tm.that(path, eq=self._canonical_default())

    def test_token_file_default_follows_xdg_state_home(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Verify the default token path resolves under ``$XDG_STATE_HOME``."""
        monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
        path = tests.u.Cli.auth_token_file_path(None)
        tests.tm.that(path.parent.parent, eq=tmp_path)
        tests.tm.that(path, eq=self._canonical_default())

    @staticmethod
    @pytest.mark.parametrize(
        "token_file",
        [
            str(Path.home() / "my_token.json"),
            "relative/token.json",
            "/var/lib/flext/t.json",
        ],
    )
    def test_token_file_path_honours_explicit_path(token_file: str) -> None:
        # Act
        """Verify that token file path honours explicit path."""
        path = tests.u.Cli.auth_token_file_path(token_file)

        # Assert — a non-blank path is returned verbatim as a Path
        tests.tm.that(path, eq=Path(token_file))

    @staticmethod
    def test_token_file_path_is_deterministic() -> None:
        # Invariant: same input always maps to the same path
        """Verify that token file path is deterministic."""
        first = tests.u.Cli.auth_token_file_path(None)
        second = tests.u.Cli.auth_token_file_path(None)
        tests.tm.that(first, eq=second)

    # ── auth_validate_credentials ─────────────────────────────────────

    @staticmethod
    @pytest.mark.parametrize(
        ("username", "password", "expect_ok"),
        c.Tests.AUTH_CRED_CASES,
    )
    def test_validate_credentials_success_reflects_non_blank_fields(
        username: str,
        password: str,
        *,
        expect_ok: bool,
    ) -> None:
        # Act
        """Verify that validate credentials success reflects non blank fields."""
        result = tests.u.Cli.auth_validate_credentials(username, password)

        # Assert — success iff both fields are non-blank
        tests.tm.ok(result.success is expect_ok)
        tests.tm.ok(result.failure is (not expect_ok))
        if expect_ok:
            tests.tm.ok(result.unwrap())

    @staticmethod
    def test_validate_credentials_reports_empty_username() -> None:
        """Verify that validate credentials reports empty username."""
        result = tests.u.Cli.auth_validate_credentials("", "secret123")
        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="Username")

    @staticmethod
    def test_validate_credentials_reports_empty_password() -> None:
        """Verify that validate credentials reports empty password."""
        result = tests.u.Cli.auth_validate_credentials("admin", "   ")
        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="Password")

    # ── auth_extract_token ────────────────────────────────────────────

    @staticmethod
    def test_extract_token_returns_token_from_mapping() -> None:
        # Arrange
        """Verify that extract token returns token from mapping."""
        token = "t" + c.ParserBooleanToken.ONE * 12
        payload: t.JsonDict = {c.Cli.DICT_KEY_LOGIN_FIELD: token}

        # Act
        result = tests.u.Cli.auth_extract_token(payload)

        # Assert — the exact token value is delivered on success
        tests.tm.ok(result)
        tests.tm.that(result.unwrap(), eq=token)

    @staticmethod
    @pytest.mark.parametrize(
        "payload",
        [{c.ContextScope.USER: "admin"}, {c.Cli.DICT_KEY_LOGIN_FIELD: ""}],
    )
    def test_extract_token_fails_when_no_usable_token(
        payload: t.JsonValue,
    ) -> None:
        # Act
        """Verify that extract token fails when no usable token."""
        result = tests.u.Cli.auth_extract_token(payload)

        # Assert — missing or empty token is a typed failure, not a value
        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(tests.tm.not_none(result.error).lower(), has="token")

    @staticmethod
    @pytest.mark.parametrize("payload", ["not-a-mapping", ["token", "value"], 42, None])
    def test_extract_token_rejects_non_mapping_payload(
        payload: t.JsonValue,
    ) -> None:
        # Act
        """Verify that extract token rejects non mapping payload."""
        result = tests.u.Cli.auth_extract_token(payload)

        # Assert — only mappings are accepted; anything else fails with mapping msg
        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(tests.tm.not_none(result.error).lower(), has="mapping")

    @staticmethod
    def test_extract_token_success_chains_through_map() -> None:
        # Behavioral: a successful result composes with r[T] combinators
        """Verify that extract token success chains through map."""
        payload: t.JsonDict = {c.Cli.DICT_KEY_LOGIN_FIELD: "abc"}
        length = tests.u.Cli.auth_extract_token(payload).map(len)
        tests.tm.ok(length)
        tests.tm.that(length.unwrap(), eq=3)
