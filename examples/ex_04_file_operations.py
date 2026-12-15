"""File Operations - Using flext-cli for File I/O in YOUR Code.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING

import examples
import flext_cli
from examples import p

if TYPE_CHECKING:
    from examples import t


if TYPE_CHECKING:
    from pathlib import Path


class ExamplesFlextCliFileOperations:
    """Public file-operations example for flext-cli consumers."""

    _EXAMPLE_REQUIRED_DATA_FIELDS: tuple[str, ...] = ("id", "name", "value")

    @staticmethod
    def save_user_preferences(
        preferences: t.JsonMapping,
        config_dir: Path,
    ) -> p.Result[bool]:
        """Save user preferences to JSON in YOUR app.

        Returns r[bool]; no bare bool sentinel.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        config_file = config_dir / "preferences.json"

        write_result = flext_cli.cli.write_json_file(config_file, preferences)

        if write_result.failure:
            flext_cli.cli.print(
                f"❌ Failed to save: {write_result.error}",
                style=examples.c.Cli.MessageStyles.BOLD_RED,
            )
            return examples.r[bool].from_failure(write_result)

        flext_cli.cli.print(
            f"✅ Saved preferences to {config_file.name}",
            style=examples.c.Cli.MessageStyles.GREEN,
        )
        return examples.r[bool].ok(value=True)

    @staticmethod
    def load_user_preferences(config_dir: Path) -> p.Result[p.Cli.LoadedConfig]:
        """Load user preferences from JSON in YOUR app: r[LoadedConfig], no None.

        Returns:
            The resulting ``p.Result[p.Cli.LoadedConfig]``.

        """
        config_file = config_dir / "preferences.json"

        read_result = flext_cli.cli.read_json_file(config_file)

        if read_result.failure:
            flext_cli.cli.print(
                f"⚠️  Could not load: {read_result.error}",
                style=examples.c.Cli.MessageStyles.YELLOW,
            )
            return examples.r[p.Cli.LoadedConfig].from_failure(read_result)
        if not isinstance(read_result.value, Mapping):
            return examples.r[p.Cli.LoadedConfig].fail(
                "Preferences content must be a mapping"
            )

        flext_cli.cli.print(
            f"✅ Loaded preferences from {config_file.name}",
            style=examples.c.Cli.MessageStyles.GREEN,
        )
        return examples.r[p.Cli.LoadedConfig].ok(
            examples.m.Cli.LoadedConfig(content=dict(read_result.value)),
        )

    @staticmethod
    def save_deployment_config(
        settings: t.JsonMapping,
        config_file: Path,
    ) -> p.Result[bool]:
        """Save deployment settings to YAML in YOUR tool.

        Returns r[bool]; no bare bool sentinel.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        write_result = flext_cli.cli.write_yaml_file(config_file, settings)

        if write_result.failure:
            flext_cli.cli.print(
                f"❌ Config save failed: {write_result.error}",
                style=examples.c.Cli.MessageStyles.BOLD_RED,
            )
            return examples.r[bool].from_failure(write_result)

        flext_cli.cli.print(
            "✅ Saved deployment settings", style=examples.c.Cli.MessageStyles.GREEN
        )
        return examples.r[bool].ok(value=True)

    @staticmethod
    def load_deployment_config(config_file: Path) -> p.Result[p.Cli.LoadedConfig]:
        """Load deployment settings from YAML in YOUR tool.

        Returns r[LoadedConfig]; no None.

        Returns:
            The resulting ``p.Result[p.Cli.LoadedConfig]``.

        """
        load_result = flext_cli.cli.load_file_auto_dict(config_file)

        if load_result.failure:
            flext_cli.cli.print(
                f"❌ Config load failed: {load_result.error}",
                style=examples.c.Cli.MessageStyles.BOLD_RED,
            )
            return examples.r[p.Cli.LoadedConfig].from_failure(load_result)

        flext_cli.cli.print(
            "✅ Loaded deployment settings", style=examples.c.Cli.MessageStyles.GREEN
        )
        return examples.r[p.Cli.LoadedConfig].ok(
            examples.m.Cli.LoadedConfig(content=load_result.value)
        )

    @staticmethod
    def validate_and_import_data(input_file: Path) -> p.Result[p.Cli.LoadedConfig]:
        """Validate and import data in YOUR ETL pipeline: r[LoadedConfig], no None.

        Returns:
            The resulting ``p.Result[p.Cli.LoadedConfig]``.

        """
        read_result = flext_cli.cli.read_json_file(input_file)

        if read_result.failure:
            flext_cli.cli.print(
                f"❌ Read failed: {read_result.error}",
                style=examples.c.Cli.MessageStyles.BOLD_RED,
            )
            return examples.r[p.Cli.LoadedConfig].from_failure(read_result)

        data = read_result.value
        if not isinstance(data, Mapping):
            return examples.r[p.Cli.LoadedConfig].fail("Input data must be a mapping")

        for field in ExamplesFlextCliFileOperations._EXAMPLE_REQUIRED_DATA_FIELDS:
            if field not in data:
                return examples.r[p.Cli.LoadedConfig].fail(
                    f"Missing required field: {field}"
                )

        flext_cli.cli.print(
            "✅ Data validated successfully", style=examples.c.Cli.MessageStyles.GREEN
        )
        return examples.r[p.Cli.LoadedConfig].ok(
            examples.m.Cli.LoadedConfig(content=data)
        )


__all__: list[str] = ["ExamplesFlextCliFileOperations"]
