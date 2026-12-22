"""Smoke tests for flext-cli examples using the public cli facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import examples
import tests

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliExamplesSmokeIntegration:
    """Covers the complete integration example."""

    @staticmethod
    def test_complete_integration_example_persists_validated_workflow_data(
        tmp_path: Path,
    ) -> None:
        """Complete integration example must persist and reload real workflow data."""
        app = examples.ExamplesFlextCliDataManager()
        app.data_file = tmp_path / "app_data.json"

        workflow_result = app.run_workflow()
        tests.tm.ok(workflow_result)
        tests.tm.ok(app.data_file.exists())

        load_result = app.load_data()
        tests.tm.ok(load_result)
        tests.tm.that(load_result.value["sample_key"], eq="sample_value")

    @staticmethod
    def test_complete_integration_example_surfaces_load_and_save_failures(
        tmp_path: Path,
    ) -> None:
        """Complete integration example must fail honestly for missing, invalid, and.

        unwritable data files.
        """
        app = examples.ExamplesFlextCliDataManager()

        app.data_file = tmp_path / "missing-app-data.json"
        missing_load = app.load_data()
        tests.tm.fail(missing_load)

        invalid_data_file = tmp_path / "invalid-app-data.json"
        invalid_data_file.write_text('["bad", "payload"]', encoding="utf-8")
        app.data_file = invalid_data_file
        invalid_load = app.load_data()
        tests.tm.fail(invalid_load)

        broken_parent = tmp_path / "broken-parent"
        broken_parent.write_text("not-a-directory", encoding="utf-8")
        app.data_file = broken_parent / "app-data.json"
        save_result = app.save_data({"key": "value"})
        tests.tm.fail(save_result)

    @staticmethod
    def test_complete_integration_example_surfaces_runtime_failures(
        tmp_path: Path,
    ) -> None:
        """Complete integration surfaces invalid JSON and publication failures."""
        app = examples.ExamplesFlextCliDataManager()

        invalid_json_file = tmp_path / "invalid-app-data.json"
        invalid_json_file.write_text("not json", encoding="utf-8")
        app.data_file = invalid_json_file
        invalid_load = app.load_data()
        tests.tm.fail(invalid_load)

        broken_parent = tmp_path / "workflow-parent"
        broken_parent.write_text("not-a-directory", encoding="utf-8")
        app.data_file = broken_parent / "workflow.json"
        workflow_failure = app.run_workflow()
        tests.tm.fail(workflow_failure)


__all__: list[str] = ["TestsFlextCliExamplesSmokeIntegration"]
