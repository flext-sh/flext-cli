"""Smoke tests for flext-cli examples using the public cli facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from typing import TYPE_CHECKING

import flext_infra

import examples
import flext_cli
import tests
from tests import c

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliExamplesSmokeFileFailures:
    """Covers file failure paths and authentication settings."""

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
    def test_file_operation_examples_surface_failure_paths(
        tmp_path: Path,
    ) -> None:
        """File examples must report invalid filesystem and payload failures."""
        broken_config_root = tmp_path / "broken-config-root"
        broken_config_root.write_text("not-a-directory", encoding="utf-8")
        tests.tm.fail(
            examples.ExamplesFlextCliFileOperations.save_user_preferences(
                {"theme": "dark"}, broken_config_root
            )
        )

        missing_preferences = (
            examples.ExamplesFlextCliFileOperations.load_user_preferences(
                tmp_path / "missing-config"
            )
        )
        tests.tm.fail(missing_preferences)

        invalid_preferences_dir = tmp_path / "invalid-preferences"
        invalid_preferences_dir.mkdir()
        (invalid_preferences_dir / "preferences.json").write_text(
            '["a", "b"]',
            encoding="utf-8",
        )
        invalid_preferences = (
            examples.ExamplesFlextCliFileOperations.load_user_preferences(
                invalid_preferences_dir
            )
        )
        tests.tm.fail(invalid_preferences)

        invalid_deployment_file = tmp_path / "invalid-deployment.yaml"
        invalid_deployment_file.write_text("- bad\n- config\n", encoding="utf-8")
        invalid_deployment = (
            examples.ExamplesFlextCliFileOperations.load_deployment_config(
                invalid_deployment_file
            )
        )
        tests.tm.fail(invalid_deployment)

        missing_import = (
            examples.ExamplesFlextCliFileOperations.validate_and_import_data(
                tmp_path / "missing-record.json"
            )
        )
        tests.tm.fail(missing_import)

        incomplete_import_file = tmp_path / "incomplete-record.json"
        incomplete_import_file.write_text(
            '{"id": 1, "name": "Alice"}',
            encoding="utf-8",
        )
        incomplete_import = (
            examples.ExamplesFlextCliFileOperations.validate_and_import_data(
                incomplete_import_file
            )
        )
        tests.tm.fail(incomplete_import)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("restore_token_file")
    def test_authentication_and_settings_examples(tmp_path: Path) -> None:
        """Auth and settings examples must work through settings and cli auth APIs."""
        flext_cli.settings.cli_token_file = str(tmp_path / "auth_token.json")

        shown_settings = examples.ExamplesFlextCliSettings.show_cli_settings()
        tests.tm.that(shown_settings, is_=tests.p.Cli.Settings)
        tests.tm.that(
            shown_settings.cli_token_file, eq=flext_cli.settings.cli_token_file
        )

        login_result = examples.ExamplesFlextCliAuthentication.login_to_service(
            "demo", "secret"
        )
        tests.tm.ok(login_result)

        token_result = examples.ExamplesFlextCliAuthentication.fetch_saved_token()
        tests.tm.ok(token_result)
        tests.tm.ok(len(token_result.value) >= c.Tests.AUTH_TOKEN_MIN_LENGTH)
        validation_result = (
            examples.ExamplesFlextCliAuthentication.validate_current_token()
        )
        tests.tm.ok(validation_result)

        locations = examples.ExamplesFlextCliSettings.show_settings_locations()
        tests.tm.that(locations.data, is_=Mapping)
        tests.tm.that(locations.data["Token Exists"], eq="Yes")

        profile_result = examples.ExamplesFlextCliSettings.load_profile_settings(
            c.DeploymentEnvironment.DEVELOPMENT,
        )
        tests.tm.ok(profile_result)
        tests.tm.ok(profile_result.value.debug)
        tests.tm.that(
            profile_result.value.cli_output_format,
            eq=c.Cli.OutputFormats.TABLE,
        )

        logout_result = examples.ExamplesFlextCliAuthentication.logout()
        tests.tm.ok(logout_result)
        cleared_result = flext_cli.cli.fetch_auth_token()
        tests.tm.fail(cleared_result)


__all__: list[str] = ["TestsFlextCliExamplesSmokeFileFailures"]
