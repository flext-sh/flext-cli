"""Settings - Using flext-cli for Settings Management in YOUR CLI.

WHEN TO USE THIS:
- Building CLI tools with configurable settings
- Need to manage environment-specific configs
- Want to load settings from environment variables
- Building tools with user preferences
- Need settings validation

FLEXT-CLI PROVIDES:
- cli - Settings management class
- settings - Canonical FlextCliSettings singleton (flat cli_* fields)
- Environment variable loading (FLEXT_*)
- Built-in validation with r
- Profile-based settings

HOW TO USE IN YOUR CLI:
Access settings through the canonical ``settings`` singleton and customize
for YOUR application

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

import examples
import flext_cli
from examples import c, p, t


class ExamplesFlextCliSettings:
    """Public settings example for flext-cli consumers."""

    @staticmethod
    def show_cli_settings() -> p.Cli.Settings:
        """Access flext-cli settings in YOUR application.

        Returns:
            The resulting ``p.Cli.Settings``.

        """
        flext_cli.cli.print("📋 Current Settings:", style=c.Cli.MessageStyles.BOLD_CYAN)
        for label, value in (
            ("Debug Mode", flext_cli.settings.debug),
            ("Log Level", flext_cli.settings.log_level),
            ("Output Format", flext_cli.settings.cli_output_format),
            ("App Name", flext_cli.settings.cli_app_name),
        ):
            flext_cli.cli.print(f"   {label}: {value}", style=c.Cli.MessageStyles.CYAN)
        return flext_cli.settings

    @staticmethod
    def show_settings_locations() -> p.Cli.DisplayData:
        """Display settings file locations for YOUR application.

        Returns:
            The resulting ``m.Cli.DisplayData``.

        """
        home_dir = Path.home()
        token_file_path = examples.u.Cli.auth_token_file_path(
            flext_cli.settings.cli_token_file
        )
        display_payload = examples.u.to_json_dict({
            "Home Directory": str(home_dir),
            "Settings Directory": str(flext_cli.settings.config_dir),
            "Token File": str(token_file_path),
            "Token Exists": "Yes" if token_file_path.exists() else "No",
        })
        examples.u.display_config_table(
            config_data=display_payload,
            headers=("Location", "Path"),
        )
        return display_payload

    @staticmethod
    def load_profile_settings(
        profile_name: c.DeploymentEnvironment = c.EXAMPLE_DEFAULT_ENVIRONMENT,
    ) -> p.Result[p.Cli.Settings]:
        """Load profile-specific settings in YOUR tool.

        Returns:
            The resulting ``p.Result[p.Cli.Settings]``.

        """
        flext_cli.cli.print(
            f"📋 Loading profile: {profile_name.value}",
            style=c.Cli.MessageStyles.BOLD_CYAN,
        )
        match profile_name:
            case c.DeploymentEnvironment.PRODUCTION:
                debug = False
                output_format = c.Cli.OutputFormats.JSON
            case c.DeploymentEnvironment.TESTING:
                debug = True
                output_format = c.Cli.OutputFormats.TABLE
            case _:
                debug = profile_name == c.DeploymentEnvironment.DEVELOPMENT
                output_format = c.Cli.OutputFormats.TABLE
        profile_config = flext_cli.settings.clone(
            debug=debug, cli_output_format=output_format
        )
        flext_cli.cli.print(
            f"✅ Profile '{profile_name.value}' loaded successfully",
            style=c.Cli.MessageStyles.GREEN,
        )
        examples.u.display_config_table(
            config_data=examples.u.to_json_dict({
                "Profile": profile_name.value,
                "Debug": str(profile_config.debug),
                "Output": profile_config.cli_output_format,
                "App Name": profile_config.cli_app_name,
            }),
        )
        return examples.r[p.Cli.Settings].ok(profile_config)

    @classmethod
    def load_application_settings(
        cls,
        settings_obj: p.Examples.AppSettingsAdvanced,
    ) -> p.Result[Mapping[str, t.JsonValue]]:
        """Load, validate, and derive application settings from the canonical model.

        Returns:
            The resulting ``p.Result[Mapping[str, t.JsonValue]]``.

        """
        flext_cli.cli.print(
            "\n⚙️  Loading Application Settings:",
            style=c.Cli.MessageStyles.BOLD_CYAN,
        )
        flext_cli.cli.print(
            "✅ Settings model created", style=c.Cli.MessageStyles.GREEN
        )
        validate_result = settings_obj.validate_to_mapping()
        if validate_result.failure:
            return examples.r[Mapping[str, t.JsonValue]].from_failure(validate_result)
        flext_cli.cli.print("✅ Settings validated", style=c.Cli.MessageStyles.GREEN)
        try:
            overridden_data = cls.apply_environment_overrides(
                validate_result.value,
                settings_obj.environment,
            )
        except (TypeError, ValueError) as exc:
            return examples.r[Mapping[str, t.JsonValue]].fail(str(exc), exception=exc)
        flext_cli.cli.print(
            "✅ Environment overrides applied", style=c.Cli.MessageStyles.GREEN
        )
        final_data = cls.initialize_services(overridden_data)
        flext_cli.cli.print("✅ Services initialized", style=c.Cli.MessageStyles.GREEN)
        flext_cli.cli.print(
            "🎉 Application settings loaded successfully!",
            style=c.Cli.MessageStyles.BOLD_GREEN,
        )
        return examples.r[Mapping[str, t.JsonValue]].ok(final_data)

    @staticmethod
    def apply_environment_overrides(
        settings: Mapping[str, t.JsonValue],
        environment: c.DeploymentEnvironment,
    ) -> Mapping[str, t.JsonValue]:
        """Apply environment-specific settings overrides.

        Returns:
            The resulting ``Mapping[str, t.JsonValue]``.

        Raises:
            TypeError: If ``isinstance(max_workers_value, bool) or not
                isinstance(max_workers_value, int)``.

        """
        result = dict(settings)
        match environment:
            case c.DeploymentEnvironment.PRODUCTION:
                max_workers_value = result.get(
                    "max_workers",
                    c.EXAMPLE_DEFAULT_MAX_WORKERS,
                )
                if isinstance(max_workers_value, bool) or not isinstance(
                    max_workers_value,
                    int,
                ):
                    raise TypeError(c.EXAMPLE_ERR_MAX_WORKERS_MUST_BE_INTEGER)
                result["max_workers"] = min(
                    max_workers_value,
                    c.EXAMPLE_PRODUCTION_MAX_WORKERS_CAP,
                )
                result["enable_metrics"] = True
            case c.DeploymentEnvironment.TESTING:
                result["max_workers"] = c.EXAMPLE_TESTING_MAX_WORKERS
                result["enable_metrics"] = False
            case _:
                pass
        return result

    @staticmethod
    def initialize_services(
        settings: Mapping[str, t.JsonValue],
    ) -> Mapping[str, t.JsonValue]:
        """Initialize services based on validated settings.

        Returns:
            The resulting ``Mapping[str, t.JsonValue]``.

        """
        result = dict(settings)
        result["services_initialized"] = True
        result["initialized_at"] = c.EXAMPLE_DEFAULT_INITIALIZED_AT
        return result


__all__: list[str] = ["ExamplesFlextCliSettings"]
