"""Public-facade getting-started example for flext-cli.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override

import examples
import flext_cli
from examples import p, s, t


class ExamplesFlextCliGettingStarted(s[t.JsonMapping]):
    """Minimal guided tour of flext-cli through public aliases and facades."""

    @staticmethod
    def build_example_settings() -> p.Result[p.Examples.MyAppSettings]:
        """Build a validated application settings model through the examples facade.

        Returns:
            The resulting ``p.Result[p.Examples.MyAppSettings]``.

        """
        settings_payload: t.JsonMapping = {
            "app_name": examples.c.EXAMPLE_DEFAULT_TOOL_NAME,
            "api_key": os.environ.get("FLEXT_EXAMPLE_API_KEY", "<demo>"),
            "max_workers": examples.c.EXAMPLE_DEFAULT_MAX_WORKERS,
            "timeout": examples.c.EXAMPLE_DEFAULT_TIMEOUT_SECONDS,
        }
        return examples.r[p.Examples.MyAppSettings].ok(
            examples.m.Examples.MyAppSettings.model_validate(settings_payload),
        )

    @staticmethod
    def persist_example_settings(
        settings: p.Examples.MyAppSettings,
    ) -> p.Result[p.Cli.LoadedConfig]:
        """Round-trip settings through the public JSON file facade.

        Returns:
            The resulting ``p.Result[p.Cli.LoadedConfig]``.

        """
        wrapped_config = examples.m.Cli.LoadedConfig(
            content=settings.model_dump(mode="json")
        )
        with TemporaryDirectory(
            prefix=f"{examples.c.EXAMPLE_DEFAULT_TEMP_SUBDIR}-"
        ) as temp_dir:
            config_path = Path(temp_dir) / "settings.json"
            return flext_cli.cli.write_json_file(
                str(config_path),
                wrapped_config.model_dump(mode="json"),
            ).flat_map(
                lambda _: flext_cli.cli.read_json_model(
                    str(config_path), examples.m.Cli.LoadedConfig
                ),
            )

    @override
    def execute(self) -> p.Result[t.JsonMapping]:
        """Run the public getting-started flow through typed examples aliases.

        Returns:
            The resulting ``p.Result[t.JsonMapping]``.

        """
        flext_cli.cli.print(
            "FLEXT CLI - Getting Started", style=examples.c.Cli.MessageStyles.BOLD_BLUE
        )
        flext_cli.cli.print(
            "===========================", style=examples.c.Cli.MessageStyles.BOLD_BLUE
        )

        flext_cli.cli.print(
            "\n1. Setup via s/base.py", style=examples.c.Cli.MessageStyles.BOLD_CYAN
        )
        runtime_snapshot: t.JsonMapping = {
            "output_format": flext_cli.settings.cli_output_format,
            "log_level": flext_cli.settings.log_level,
            "verbose": flext_cli.settings.cli_verbose,
            "quiet": flext_cli.settings.cli_quiet,
        }
        examples.u.display_config_table(
            examples.u.to_json_dict(runtime_snapshot),
            headers=examples.c.EXAMPLE_TABLE_HEADERS_SETTING_VALUE,
        )

        settings_result = self.build_example_settings()
        if settings_result.failure:
            return examples.r[t.JsonMapping].from_failure(settings_result)

        flext_cli.cli.print(
            "\n2. Pydantic 2 models via m.Examples",
            style=examples.c.Cli.MessageStyles.BOLD_CYAN,
        )
        app_settings = settings_result.value
        app_settings.display(flext_cli.cli)

        loaded_result = self.persist_example_settings(app_settings)
        if loaded_result.failure:
            return examples.r[t.JsonMapping].from_failure(loaded_result)

        flext_cli.cli.print(
            "\n3. Public cli facade round-trip",
            style=examples.c.Cli.MessageStyles.BOLD_CYAN,
        )
        loaded_config = loaded_result.value
        roundtrip_summary = examples.m.Cli.DisplayData(
            data={
                "loaded_keys": ", ".join(loaded_config.content.keys()),
                "api_key_present": str(bool(loaded_config.content.get("api_key"))),
                "max_workers": str(loaded_config.content.get("max_workers")),
                "timeout": str(loaded_config.content.get("timeout")),
            },
        )
        examples.u.display_config_table(
            roundtrip_summary,
            headers=examples.c.EXAMPLE_TABLE_HEADERS_SETTING_VALUE,
        )

        flext_cli.cli.print(
            "\n4. Railway result ergonomics",
            style=examples.c.Cli.MessageStyles.BOLD_CYAN,
        )
        result_summary: t.JsonMapping = {
            "ok.success": examples
            .r[str]
            .ok(examples.c.EXAMPLE_MSG_OPERATION_COMPLETED)
            .success,
            "fail.failure": examples
            .r[str]
            .fail(examples.c.EXAMPLE_MSG_ERROR_SOMETHING_FAILED)
            .failure,
            "settings_model": type(app_settings).__name__,
            "loaded_model": type(loaded_config).__name__,
        }
        examples.u.display_config_table(
            examples.u.to_json_dict(result_summary),
            headers=examples.c.EXAMPLE_TABLE_HEADERS_SETTING_VALUE,
        )

        summary: t.JsonMapping = {
            "app_name": app_settings.app_name,
            "output_format": flext_cli.settings.cli_output_format,
            "loaded_field_count": len(loaded_config.content),
            "result_contract": "public-r",
        }
        examples.u.print_demo_completion(
            "Getting started",
            (
                "setup through s/base.py",
                "Pydantic 2 validation via m.Examples",
                "typed JSON round-trip through cli",
                "runtime aliases through examples",
            ),
        )
        return examples.r[t.JsonMapping].ok(summary)


__all__: list[str] = ["ExamplesFlextCliGettingStarted"]
