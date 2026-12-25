"""Smoke tests for flext-cli examples using the public cli facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from flext_infra import FlextInfraTestRunner

from examples import ExamplesFlextCliAuthentication, ExamplesFlextCliSettings
from flext_cli import cli
from tests import c, settings, tm


class TestsFlextCliExamplesSmokeAuthentication:
    """Covers authentication failures and settings branches."""

    @FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def restore_token_file() -> Iterator[None]:
        """Restore the canonical token file setting after an example mutates it."""
        original_token_file = settings.cli_token_file
        try:
            yield
        finally:
            settings.cli_token_file = original_token_file

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.usefixtures("restore_token_file")
    def test_authentication_example_surfaces_missing_invalid_and_failed_login(
        tmp_path: Path,
    ) -> None:
        """Authentication example must handle no-session, invalid-token, and bad-login.

        cases.
        """
        token_path = tmp_path / "auth_token.json"
        settings.cli_token_file = str(token_path)

        missing_token = ExamplesFlextCliAuthentication.fetch_saved_token()
        tm.fail(missing_token)
        missing_validation = ExamplesFlextCliAuthentication.validate_current_token()
        tm.fail(missing_validation)

        missing_logout = ExamplesFlextCliAuthentication.logout()
        tm.fail(missing_logout)

        invalid_login = ExamplesFlextCliAuthentication.login_to_service("", "")
        tm.fail(invalid_login)

        short_token_result = cli.save_auth_token("short-token")
        tm.ok(short_token_result)
        short_validation = ExamplesFlextCliAuthentication.validate_current_token()
        tm.fail(short_validation)

        broken_token_path = tmp_path / "token-dir"
        broken_token_path.mkdir()
        settings.cli_token_file = str(broken_token_path)
        directory_logout = ExamplesFlextCliAuthentication.logout()
        tm.fail(directory_logout)
        tm.ok(broken_token_path.exists())

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.usefixtures("restore_token_file")
    def test_authentication_example_surfaces_logout_unlink_failure(
        tmp_path: Path,
    ) -> None:
        """Authentication example tolerates token-removal errors.

        The example must keep going when token removal raises an OS error.
        """
        token_path = tmp_path / "auth_token.json"
        settings.cli_token_file = str(token_path)

        # Real OS-level failure, no patching: a directory at the token path
        # makes ``unlink`` raise IsADirectoryError through the public logout
        # flow for any user, root included.
        token_path.mkdir()
        logout_result = ExamplesFlextCliAuthentication.logout()
        tm.fail(logout_result)
        tm.ok(token_path.exists())

    @staticmethod
    def test_settings_example_surfaces_profile_and_override_branches(
        tmp_path: Path,
    ) -> None:
        """Settings example covers profile and override failures.

        The example must cover alternate profiles and environment override
        failures.
        """
        production_profile = ExamplesFlextCliSettings.load_profile_settings(
            c.DeploymentEnvironment.PRODUCTION,
        )
        tm.ok(production_profile)
        tm.that(
            production_profile.value.cli_output_format,
            eq=c.Cli.OutputFormats.JSON,
        )

        testing_settings = ExamplesFlextCliSettings.apply_environment_overrides(
            {
                "max_workers": 8,
                "enable_metrics": True,
                "temp_dir": str(tmp_path / "testing-cache"),
            },
            c.DeploymentEnvironment.TESTING,
        )
        tm.that(testing_settings["max_workers"], eq=1)
        tm.that(testing_settings["enable_metrics"], eq=False)

        with FlextInfraTestRunner.nodes.raises(TypeError):
            ExamplesFlextCliSettings.apply_environment_overrides(
                {"max_workers": "bad", "enable_metrics": False},
                c.DeploymentEnvironment.PRODUCTION,
            )


__all__: list[str] = ["TestsFlextCliExamplesSmokeAuthentication"]
