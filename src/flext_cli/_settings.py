"""FLEXT CLI settings — flat, env-sourceable scalars only (§2.6).

Settings carry ONLY simple scalars (``str | int | bool | float``) loadable
from ``.env`` / environment / CLI flags. Composed, nested, or validated
structures belong in ``config`` (``_config.py``); behavior (such as
test-runtime detection) lives in ``_utilities/settings.py`` behind ``u.Cli``
— never on the settings model.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Annotated, ClassVar

from flext_core import FlextSettings, FlextSettingsConfig, m

from flext_cli._constants import FlextCliConstantsSettings


class FlextCliSettings(FlextSettings):
    """CLI settings: flat scalars under the ``FLEXT_CLI_`` env prefix."""

    model_config: ClassVar[FlextSettingsConfig.SettingsConfigDict] = (
        FlextSettingsConfig.SettingsConfigDict(
            env_prefix="FLEXT_CLI_",
            extra="ignore",
        )
    )

    cli_verbose: Annotated[bool, m.Field(description="Verbose output")] = False
    cli_quiet: Annotated[bool, m.Field(description="Quiet output")] = False
    cli_app_name: Annotated[str, m.Field(description="CLI application name")] = (
        "flext-cli"
    )
    cli_log_verbosity: Annotated[
        str,
        m.Field(description="Log format (compact, detailed, full)"),
    ] = "compact"
    cli_no_color: Annotated[bool, m.Field(description="Disable colored output")] = False
    cli_output_format: Annotated[
        str,
        m.Field(description="Output format (table, json, yaml, csv, plain)"),
    ] = "table"
    cli_process_heartbeat_seconds: Annotated[
        float,
        m.Field(
            gt=0,
            lt=FlextCliConstantsSettings.CLI_PROCESS_HEARTBEAT_MAX_SECONDS,
            description="Progress heartbeat interval for live child processes",
        ),
    ] = 30.0
    cli_pipeline_max_workers: Annotated[
        int,
        m.Field(ge=1, description="Maximum concurrent stages in one pipeline wave"),
    ] = 4
    cli_publish_durable: Annotated[
        bool,
        m.Field(
            description=(
                "Whether file-change publication syncs each staged inode and"
                " changed directory (WriteDurability.DURABLE); false declares"
                " SCRATCH trees no reader recovers after a crash."
            ),
        ),
    ] = True
    cli_config_file: Annotated[
        str | None,
        m.Field(description="Path to settings file"),
    ] = None
    cli_token_file: Annotated[
        str | None,
        m.Field(description="Path to auth token file"),
    ] = None
    cli_ci: Annotated[
        bool,
        m.Field(description="Whether the current runtime is a CI environment."),
    ] = False
    cli_pytest_current_test: Annotated[
        str | None,
        m.Field(description="Current pytest test identifier."),
    ] = None
    cli_shell_command: Annotated[
        str | None,
        m.Field(description="Current shell command propagated by the runtime."),
    ] = None


settings: FlextCliSettings
"""The process-wide validated settings singleton; resolved on first read."""


def __getattr__(name: str) -> FlextCliSettings:
    """Resolve the settings singleton only when it is read.

    Returns:
        The fetched ``FlextCliSettings`` singleton for the ``settings`` name.

    Raises:
        AttributeError: For any other name.

    """
    if name == "settings":
        return FlextCliSettings.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextCliSettings", "settings"]
