"""Authentication - Using flext-cli for Auth in YOUR CLI Application.

WHEN TO USE THIS:
- Building CLI tools that need authentication
- Managing API tokens and credentials
- Need to persist auth tokens securely
- Implementing login/logout functionality
- Building tools that call authenticated APIs

FLEXT-CLI PROVIDES:
- save_auth_token() - Save token to secure location
- fetch_auth_token() - Retrieve saved token
- validate_credentials() - Credential validation
- authenticate() - Full auth flow
- r error handling - No try/except needed

HOW TO USE IN YOUR CLI:
Add authentication to YOUR CLI tool using flext-cli's built-in auth functions

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from typing import TYPE_CHECKING

import examples
import flext_cli

if TYPE_CHECKING:
    from examples import p


class ExamplesFlextCliAuthentication:
    """Public authentication example for flext-cli consumers."""

    # Named threshold keeps the example Ruff-clean (no magic value) and
    # documents the minimum valid token length.
    _MIN_VALID_TOKEN_LENGTH = 20

    @staticmethod
    def login_to_service(username: str, password: str) -> p.Result[bool]:
        """Login and save token in YOUR CLI application.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        auth_result = flext_cli.cli.authenticate({
            "username": username,
            "password": password,
        })
        if auth_result.failure:
            flext_cli.cli.print(
                f"❌ Login failed: {auth_result.error}",
                style=examples.c.Cli.MessageStyles.BOLD_RED,
            )
            return examples.r[bool].from_failure(auth_result)
        token_file_path = examples.u.Cli.auth_token_file_path(
            flext_cli.settings.cli_token_file
        )
        flext_cli.cli.print(
            "✅ Login successful!", style=examples.c.Cli.MessageStyles.GREEN
        )
        flext_cli.cli.print(
            f"   Token saved to: {token_file_path}",
            style=examples.c.Cli.MessageStyles.CYAN,
        )
        return examples.r[bool].ok(value=True)

    @staticmethod
    def fetch_saved_token() -> p.Result[str]:
        """Retrieve saved auth token in YOUR CLI.

        Returns:
            The resulting ``p.Result[str]``.

        """
        token_result = flext_cli.cli.fetch_auth_token()
        if token_result.failure:
            flext_cli.cli.print(
                f"⚠️  Not authenticated: {token_result.error}",
                style=examples.c.Cli.MessageStyles.YELLOW,
            )
            return examples.r[str].from_failure(token_result)
        return examples.r[str].ok(token_result.value)

    @staticmethod
    def validate_current_token() -> p.Result[bool]:
        """Validate the saved token and return the explicit outcome.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        token_result = flext_cli.cli.fetch_auth_token()
        if token_result.failure:
            flext_cli.cli.print(
                "⚠️  No token found", style=examples.c.Cli.MessageStyles.YELLOW
            )
            return examples.r[bool].from_failure(token_result)
        token = token_result.value
        if len(token) < ExamplesFlextCliAuthentication._MIN_VALID_TOKEN_LENGTH:
            flext_cli.cli.print(
                "❌ Invalid token format", style=examples.c.Cli.MessageStyles.BOLD_RED
            )
            return examples.r[bool].fail("Invalid token format")
        token_file_path = examples.u.Cli.auth_token_file_path(
            flext_cli.settings.cli_token_file
        )
        flext_cli.cli.print(
            "✅ Token is valid", style=examples.c.Cli.MessageStyles.GREEN
        )
        flext_cli.cli.print(
            f"   Token: {token[:30]}...", style=examples.c.Cli.MessageStyles.CYAN
        )
        flext_cli.cli.print(
            f"   Token file: {token_file_path}", style=examples.c.Cli.MessageStyles.CYAN
        )
        return examples.r[bool].ok(value=True)

    @staticmethod
    def logout() -> p.Result[bool]:
        """Logout and clear the saved token if a session exists.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        token_file_path = examples.u.Cli.auth_token_file_path(
            flext_cli.settings.cli_token_file
        )
        if not token_file_path.exists():
            flext_cli.cli.print(
                "⚠️  No active session", style=examples.c.Cli.MessageStyles.YELLOW
            )
            return examples.r[bool].fail("No active session")
        try:
            token_file_path.unlink()
        except OSError as exc:
            flext_cli.cli.print(
                f"❌ Logout failed: {exc}", style=examples.c.Cli.MessageStyles.BOLD_RED
            )
            return examples.r[bool].fail(str(exc), exception=exc)
        flext_cli.cli.print(
            "✅ Logged out successfully", style=examples.c.Cli.MessageStyles.GREEN
        )
        flext_cli.cli.print(
            f"   Token removed from: {token_file_path}",
            style=examples.c.Cli.MessageStyles.CYAN,
        )
        return examples.r[bool].ok(value=True)


__all__: list[str] = ["ExamplesFlextCliAuthentication"]
