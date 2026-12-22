"""Smoke tests for flext-cli examples using the public cli facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import flext_infra

import examples
import flext_cli
import tests
from tests import c


class TestsFlextCliExamplesSmokeAuthentication:
    """Covers authentication failures and settings branches."""

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def restore_token_file() -> Iterator[None]:
        """Restore the canonical token file setting after an example mutates it."""
        original_token_file = flext_cli.settings.cli_token_file
        try:
            yield
        finally:
            flext_cli.settings.cli_token_file = original_token_file

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("restore_token_file")
    def test_authentication_example_surfaces_missing_invalid_and_failed_login(
        tmp_path: Path,
    ) -> None:
        """Authentication example must handle no-session, invalid-token, and bad-login.

        cases.
        """
        token_path = tmp_path / "auth_token.json"
        flext_cli.settings.cli_token_file = str(token_path)

        missing_token = examples.ExamplesFlextCliAuthentication.fetch_saved_token()
        tests.tm.fail(missing_token)
        missing_validation = (
            examples.ExamplesFlextCliAuthentication.validate_current_token()
        )
        tests.tm.fail(missing_validation)

        missing_logout = examples.ExamplesFlextCliAuthentication.logout()
        tests.tm.fail(missing_logout)

        invalid_login = examples.ExamplesFlextCliAuthentication.login_to_service("", "")
        tests.tm.fail(invalid_login)

        short_token_result = flext_cli.cli.save_auth_token("short-token")
        tests.tm.ok(short_token_result)
        short_validation = (
            examples.ExamplesFlextCliAuthentication.validate_current_token()
        )
        tests.tm.fail(short_validation)

        broken_token_path = tmp_path / "token-dir"
        broken_token_path.mkdir()
        flext_cli.settings.cli_token_file = str(broken_token_path)
        directory_logout = examples.ExamplesFlextCliAuthentication.logout()
        tests.tm.fail(directory_logout)
        tests.tm.ok(broken_token_path.exists())

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("restore_token_file")
    def test_authentication_example_surfaces_logout_unlink_failure(
        tmp_path: Path,
    ) -> None:
        """Authentication example tolerates token-removal errors.

        The example must keep going when token removal raises an OS error.
        """
        token_path = tmp_path / "auth_token.json"
        flext_cli.settings.cli_token_file = str(token_path)

        # Real OS-level failure, no patching: a directory at the token path
        # makes ``unlink`` raise IsADirectoryError through the public logout
        # flow for any user, root included.
        token_path.mkdir()
        logout_result = examples.ExamplesFlextCliAuthentication.logout()
        tests.tm.fail(logout_result)
        tests.tm.ok(token_path.exists())

    @staticmethod
    def test_settings_example_surfaces_profile_and_override_branches(
        tmp_path: Path,
    ) -> None:
        """Settings example covers profile and override failures.

        The example must cover alternate profiles and environment override
        failures.
        """
        production_profile = examples.ExamplesFlextCliSettings.load_profile_settings(
            c.DeploymentEnvironment.PRODUCTION,
        )
        tests.tm.ok(production_profile)
        tests.tm.that(
            production_profile.value.cli_output_format,
            eq=c.Cli.OutputFormats.JSON,
        )

        testing_settings = (
            examples.ExamplesFlextCliSettings.apply_environment_overrides(
                {
                    "max_workers": 8,
                    "enable_metrics": True,
                    "temp_dir": str(tmp_path / "testing-cache"),
                },
                c.DeploymentEnvironment.TESTING,
            )
        )
        tests.tm.that(testing_settings["max_workers"], eq=1)
        tests.tm.that(testing_settings["enable_metrics"], eq=False)

        with flext_infra.FlextInfraTestRunner.nodes.raises(TypeError):
            examples.ExamplesFlextCliSettings.apply_environment_overrides(
                {"max_workers": "bad", "enable_metrics": False},
                c.DeploymentEnvironment.PRODUCTION,
            )


__all__: list[str] = ["TestsFlextCliExamplesSmokeAuthentication"]
