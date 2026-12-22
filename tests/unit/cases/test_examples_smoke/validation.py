"""Smoke tests for flext-cli examples using the public cli facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import examples
import tests


class TestsFlextCliExamplesSmokeValidation:
    """Covers business rule and Pydantic validation examples."""

    @staticmethod
    def test_business_rules_preserve_input_and_validate_subclass_constraints() -> None:
        """Port replacement respects consumer constraints and frozen inputs."""
        restricted = tests.m.Tests.RestrictedDatabaseConfig(
            host="db.example.com",
            port=5432,
            name="prod",
            username=tests.c.ContextScope.USER,
            password="p" + "3" * 10,
            ssl_enabled=True,
            connection_pool=10,
        )
        original = restricted.model_dump()
        rejected = examples.ExamplesFlextCliPydanticDrivenCli.validate_business_rules(
            restricted,
        )
        tests.tm.fail(rejected)
        tests.tm.that(rejected.exception, is_=tests.c.ValidationError)
        tests.tm.that(restricted.model_dump(), eq=original)

        unrestricted = tests.m.Examples.AdvancedDatabaseConfig.model_validate(original)
        accepted = examples.ExamplesFlextCliPydanticDrivenCli.validate_business_rules(
            unrestricted,
        )
        tests.tm.ok(accepted)
        tests.tm.that(accepted.value.port, eq=5433)
        tests.tm.that(unrestricted.model_dump(), eq=original)

        unchanged = examples.ExamplesFlextCliPydanticDrivenCli.validate_business_rules(
            accepted.value,
        )
        tests.tm.ok(unchanged)
        tests.tm.ok(unchanged.value is accepted.value)

    @staticmethod
    def test_settings_and_pydantic_examples_validate_production_flow(
        tmp_path: Path,
    ) -> None:
        """Settings examples consume injected models and typed workflow rules."""
        cache_dir = tmp_path / "cache"
        settings_result = examples.ExamplesFlextCliSettings.load_application_settings(
            tests.m.Examples.AppSettingsAdvanced(
                environment=tests.c.DeploymentEnvironment.PRODUCTION,
                api_key="k" + "3" * 14,
                max_workers=25,
                temp_dir=cache_dir,
            ),
        )
        tests.tm.ok(settings_result)
        tests.tm.that(settings_result.value["max_workers"], eq=20)
        tests.tm.that(settings_result.value["enable_metrics"], eq=True)
        tests.tm.that(settings_result.value["services_initialized"], eq=True)
        tests.tm.ok(Path(str(settings_result.value["temp_dir"])).exists())

        database_result = (
            examples.ExamplesFlextCliPydanticDrivenCli.create_database_config_from_cli()
        )
        tests.tm.ok(database_result)
        tests.tm.that(database_result.value.port, eq=5433)
        tests.tm.ok(database_result.value.ssl_enabled)
        tests.tm.that(database_result.value.connection_pool, eq=20)

    @staticmethod
    def test_pydantic_driven_example_surfaces_validation_and_connection_failures() -> (
        None
    ):
        """Fail a Pydantic-driven example through its public railway steps."""
        missing_fields = (
            examples.ExamplesFlextCliPydanticDrivenCli.validate_required_fields({
                "host": "db.example.com"
            })
        )
        tests.tm.fail(missing_fields)

        invalid_model = (
            examples.ExamplesFlextCliPydanticDrivenCli
        ).convert_and_validate_with_pydantic(
            tests.u.Cli.JSON_MAPPING_ADAPTER.validate_python({
                "host": "db.example.com",
                "port": "bad-port",
                "name": "prod",
                "username": tests.c.ContextScope.USER,
                "password": tests.c.Tests.CREDENTIAL_SAMPLE_VALUE,
                "ssl_enabled": True,
                "connection_pool": 10,
            }),
        )
        tests.tm.fail(invalid_model)

        base_config = (
            examples.ExamplesFlextCliPydanticDrivenCli
        ).convert_and_validate_with_pydantic(
            tests.u.Cli.JSON_MAPPING_ADAPTER.validate_python({
                "host": "db.example.com",
                "port": 5432,
                "name": "prod",
                "username": tests.c.ContextScope.USER,
                "password": "p" + "3" * 10,
                "ssl_enabled": False,
                "connection_pool": 10,
            }),
        )
        tests.tm.ok(base_config)

        payload = base_config.value.model_dump(mode="json")
        required_fields = (
            examples.ExamplesFlextCliPydanticDrivenCli.validate_required_fields(
                payload,
            )
        )
        tests.tm.ok(required_fields, eq=payload)

        oversized_localhost = base_config.value.model_copy(
            update={"host": "localhost", "connection_pool": 60},
        )
        business_rule_result = (
            examples.ExamplesFlextCliPydanticDrivenCli.validate_business_rules(
                oversized_localhost
            )
        )
        tests.tm.fail(business_rule_result)

        failing_connection = base_config.value.model_copy(
            update={"host": "fail-db.example.com"},
        )
        connection_result = (
            examples.ExamplesFlextCliPydanticDrivenCli.perform_connection_test(
                failing_connection
            )
        )
        tests.tm.fail(connection_result)


__all__: list[str] = ["TestsFlextCliExamplesSmokeValidation"]
