"""Behavioral tests for public flext-cli example models and utilities.

Contract under test (public API only):
- ``m.Examples.MyAppSettings`` / ``AppSettingsAdvanced`` / ``AdvancedDatabaseConfig``
  construction, field validation, and ``validate_to_mapping`` returning ``r[T]``.
- ``u.to_json_dict`` normalization and the void rendering helpers rendering without
  raising through their public signatures.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import flext_infra
import pytest

import flext_cli
import tests
from tests import c, t

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliModelsUtilitiesExampleCov:
    """Exercise the public examples model and utility contracts."""

    # ------------------------------------------------------------------
    # MyAppSettings: explicit typed input contract
    # ------------------------------------------------------------------

    @staticmethod
    def test_my_app_settings_uses_canonical_defaults() -> None:
        """Build the pure model without reading ambient process state."""
        settings = tests.m.Examples.MyAppSettings()

        tests.tm.that(settings.app_name, eq=c.EXAMPLE_DEFAULT_TOOL_NAME)
        tests.tm.that(settings.max_workers, eq=c.EXAMPLE_DEFAULT_MAX_WORKERS)
        tests.tm.that(settings.timeout, eq=c.EXAMPLE_DEFAULT_TIMEOUT_SECONDS)

    @staticmethod
    def test_my_app_settings_accepts_explicit_typed_values() -> None:
        """Explicit values cross the model boundary without ambient overrides."""
        settings = tests.m.Examples.MyAppSettings(
            app_name="explicit-tool",
            api_key="k" + c.ParserBooleanToken.ZERO * 14,
            max_workers=9,
            timeout=45,
        )

        tests.tm.that(settings.app_name, eq="explicit-tool")
        tests.tm.that(settings.api_key, eq="k" + c.ParserBooleanToken.ZERO * 14)
        tests.tm.that(settings.max_workers, eq=9)
        tests.tm.that(settings.timeout, eq=45)

    # ------------------------------------------------------------------
    # AppSettingsAdvanced.validate_to_mapping: r[T] outcomes
    # ------------------------------------------------------------------

    @staticmethod
    def test_advanced_settings_fail_when_api_key_missing_in_production(
        tmp_path: Path,
    ) -> None:
        """Verify that advanced settings fail when api key missing in production."""
        outcome = tests.m.Examples.AppSettingsAdvanced(
            environment=c.DeploymentEnvironment.PRODUCTION,
            temp_dir=tmp_path / "created-temp-dir",
        ).validate_to_mapping()

        tests.tm.fail(outcome, has="API_KEY is required in production")

    @staticmethod
    def test_advanced_settings_fail_when_temp_dir_is_a_file(
        tmp_path: Path,
    ) -> None:
        """Verify that advanced settings fail when temp dir is a file."""
        bad_temp_dir = tmp_path / "not-a-dir"
        bad_temp_dir.write_text("broken", encoding="utf-8")
        outcome = tests.m.Examples.AppSettingsAdvanced(
            api_key="k" + c.ParserBooleanToken.ONE * 14,
            temp_dir=bad_temp_dir,
        ).validate_to_mapping()

        tests.tm.fail(outcome, has="TEMP_DIR must be a directory")

    @staticmethod
    def test_advanced_settings_success_masks_api_key(tmp_path: Path) -> None:
        """Verify that advanced settings success masks api key."""
        good_temp_dir = tmp_path / "temp-ok"
        mapping: t.JsonMapping = tests.tm.ok(
            tests.m.Examples.AppSettingsAdvanced(
                api_key="k" + "2" * 14,
                environment=c.DeploymentEnvironment.PRODUCTION,
                temp_dir=good_temp_dir,
            ).validate_to_mapping(),
        )

        # Success payload masks the secret and creates the temp directory.
        tests.tm.that(mapping["api_key"], eq="***")
        tests.tm.that(mapping["temp_dir"], eq=str(good_temp_dir))
        tests.tm.ok(good_temp_dir.is_dir())

    # ------------------------------------------------------------------
    # Field validation raises from the model boundary
    # ------------------------------------------------------------------

    @staticmethod
    @pytest.mark.parametrize(
        ("kwargs", "match"),
        [
            ({"log_level": "verbose"}, "LOG_LEVEL must be one of"),
            ({"database_url": c.EXAMPLE_INVALID_URL}, c.EXAMPLE_ERR_INVALID_DB_URL),
            ({"redis_url": c.EXAMPLE_INVALID_URL}, c.EXAMPLE_ERR_INVALID_REDIS_URL),
        ],
    )
    def test_advanced_settings_rejects_invalid_field(
        kwargs: t.JsonMapping,
        match: str,
    ) -> None:
        """Verify that advanced settings rejects invalid field."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(ValueError, match=match):
            tests.m.Examples.AppSettingsAdvanced.model_validate(kwargs)

    @staticmethod
    @pytest.mark.parametrize("host", ["127.0.0.1", "localhost", "db.example.com"])
    def test_database_config_accepts_valid_host(host: str) -> None:
        """Verify that database config accepts valid host."""
        config = tests.m.Examples.AdvancedDatabaseConfig(
            host=host,
            name="production",
            username="db-user",
            password=c.Tests.CREDENTIAL_SAMPLE_VALUE,
        )

        tests.tm.that(config.host, eq=host)

    @staticmethod
    def test_database_config_rejects_invalid_host() -> None:
        """Verify that database config rejects invalid host."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match=c.EXAMPLE_ERR_INVALID_HOST
        ):
            tests.m.Examples.AdvancedDatabaseConfig(
                host="invalid-host",
                name="production",
                username="db-user",
                password=c.Tests.CREDENTIAL_SAMPLE_VALUE,
            )

    # ------------------------------------------------------------------
    # Utilities: to_json_dict normalization + void renderers
    # ------------------------------------------------------------------

    @staticmethod
    @pytest.mark.parametrize(
        ("payload", "key", "expected"),
        [
            ({"workers": 4, "enabled": True}, "workers", 4),
            ({"workers": 4, "enabled": True}, "enabled", True),
            ({"name": "demo"}, "name", "demo"),
            (
                {"nested": {"items": [1, None, False]}},
                "nested",
                {"items": [1, None, False]},
            ),
        ],
    )
    def test_to_json_dict_preserves_values(
        payload: t.JsonMapping,
        key: str,
        expected: t.JsonValue,
    ) -> None:
        """Verify that to json dict preserves values."""
        display = tests.u.to_json_dict(payload)

        tests.tm.ok(display.data[key] == expected)

    @staticmethod
    def test_public_renderers_do_not_raise() -> None:
        """Verify that public renderers do not raise."""
        settings = tests.m.Examples.MyAppSettings(
            app_name="demo",
            api_key="k" + "3" * 14,
            max_workers=4,
            timeout=30,
        )

        # Void public rendering helpers must complete through their public
        # signatures without raising.
        settings.display(flext_cli.cli)
        tests.u.display_config_table(tests.u.to_json_dict({"workers": 4}))
        tests.u.display_config_table(settings)
        tests.u.print_demo_completion("Demo", ("feature-a", "feature-b"))
        tests.u.display_success_summary(
            "Database configuration",
            tests.m.Cli.SuccessSummaryDetails({
                "host": "db.example.com",
                "port": "5432",
            }),
        )
