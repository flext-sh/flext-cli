"""Smoke tests for flext-cli examples using the public cli facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import examples
import flext_cli
import tests

if TYPE_CHECKING:
    from pathlib import Path

# NOTE (multi-agent, mro-wkii.17 / agent: make_ssot_audit): file fixtures are
# validated models, serialized once at egress and validated once at ingress.


class TestsFlextCliExamplesSmokeGettingStarted:
    """Covers getting started, output and file examples."""

    @staticmethod
    def test_getting_started_and_output_examples() -> None:
        """Examples must round-trip settings data and format tables via cli."""
        example = examples.ExamplesFlextCliGettingStarted()
        settings_result = example.build_example_settings()
        tests.tm.ok(settings_result)

        roundtrip_result = example.persist_example_settings(settings_result.value)
        tests.tm.ok(roundtrip_result)
        tests.tm.that(
            roundtrip_result.value.content["app_name"],
            eq=settings_result.value.app_name,
        )

        execute_result = example.execute()
        tests.tm.ok(execute_result)
        tests.tm.that(
            execute_result.value["app_name"], eq=settings_result.value.app_name
        )

        report_rows = (
            tests.m.Tests.ReportRow(id=1, name="Alice", status="active"),
            tests.m.Tests.ReportRow(id=2, name="Bob", status="inactive"),
        )
        report_result = examples.ExamplesFlextCliOutputFormatting.export_report(
            tuple(row.model_dump(mode="json") for row in report_rows),
        )
        tests.tm.ok(report_result)
        tests.tm.that(report_result.value, has="Alice")
        tests.tm.that(report_result.value, has="Bob")

    @staticmethod
    def test_file_operation_examples(tmp_path: Path) -> None:
        """File-oriented examples must use cli file APIs successfully."""
        config_dir = tmp_path / "settings"
        config_dir.mkdir()
        preferences = tests.m.Tests.UserPreferences(theme="dark", notifications=True)

        save_preferences_result = (
            examples.ExamplesFlextCliFileOperations.save_user_preferences(
                preferences.model_dump(mode="json"),
                config_dir,
            )
        )
        tests.tm.ok(save_preferences_result)
        tests.tm.ok(save_preferences_result.value)

        preferences_result = (
            examples.ExamplesFlextCliFileOperations.load_user_preferences(config_dir)
        )
        tests.tm.ok(preferences_result)
        loaded_preferences = tests.m.Tests.UserPreferences.model_validate(
            preferences_result.value.content,
        )
        tests.tm.that(loaded_preferences, eq=preferences)

        deployment_file = tmp_path / "deployment.yaml"
        deployment_config = tests.m.Tests.DeploymentConfig(
            environment="dev", replicas=2
        )
        save_deployment_result = (
            examples.ExamplesFlextCliFileOperations.save_deployment_config(
                deployment_config.model_dump(mode="json"),
                deployment_file,
            )
        )
        tests.tm.ok(save_deployment_result)
        tests.tm.ok(save_deployment_result.value)

        deployment_result = (
            examples.ExamplesFlextCliFileOperations.load_deployment_config(
                deployment_file
            )
        )
        tests.tm.ok(deployment_result)
        loaded_deployment = tests.m.Tests.DeploymentConfig.model_validate(
            deployment_result.value.content,
        )
        tests.tm.that(loaded_deployment, eq=deployment_config)

        import_file = tmp_path / "record.json"
        record = tests.m.Tests.ImportRecord(id=1, name="Alice", value="ok")
        write_result = flext_cli.cli.write_json_file(
            import_file, record.model_dump(mode="json")
        )
        tests.tm.ok(write_result)
        validation_result = (
            examples.ExamplesFlextCliFileOperations.validate_and_import_data(
                import_file
            )
        )
        tests.tm.ok(validation_result)
        loaded_record = tests.m.Tests.ImportRecord.model_validate(
            validation_result.value.content,
        )
        tests.tm.that(loaded_record, eq=record)


__all__: list[str] = ["TestsFlextCliExamplesSmokeGettingStarted"]
