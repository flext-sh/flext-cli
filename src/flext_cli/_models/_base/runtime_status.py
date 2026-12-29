"""CLI Pydantic domain models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Annotated, ClassVar

from flext_core import m

from flext_cli import p, t


class FlextCliModelsBaseRuntimeStatus:
    """Declares the CLI runtime status, settings snapshot and service options."""

    class RuntimeComponents(m.BaseModel):
        """Availability state for canonical CLI runtime components."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(extra="forbid", frozen=True)
        settings: Annotated[str, m.Field(description="Settings component state")]
        formatters: Annotated[str, m.Field(description="Formatters component state")]
        prompts: Annotated[str, m.Field(description="Prompts component state")]
        rules: Annotated[str, m.Field(description="Rules component state")]

    class RuntimeStatus(m.BaseModel):
        """Canonical public CLI runtime status payload."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(extra="forbid", frozen=True)
        status: Annotated[str, m.Field(description="Overall service state")]
        service: Annotated[str, m.Field(description="Service identifier")]
        timestamp: Annotated[str, m.Field(description="Status generation timestamp")]
        version: Annotated[str, m.Field(description="CLI version")]
        components: Annotated[
            FlextCliModelsBaseRuntimeStatus.RuntimeComponents,
            m.Field(description="Component availability states"),
        ]

    class SettingsSnapshot(m.Value):
        """Snapshot of current CLI settings information."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(frozen=True, extra="forbid")

        settings_dir: Annotated[str, m.Field(description="Settings directory path")] = (
            ""
        )

        settings_exists: Annotated[
            bool,
            m.Field(description="Whether settings directory exists"),
        ] = False

        settings_readable: Annotated[
            bool,
            m.Field(description="Whether settings directory is readable"),
        ] = False

        settings_writable: Annotated[
            bool,
            m.Field(description="Whether settings directory is writable"),
        ] = False

        timestamp: Annotated[str, m.Field(description="Timestamp of snapshot")] = ""

    class ServiceOptions(m.ArbitraryTypesModel):
        """Caller-selected native collaborators shared by CLI service instances."""

        structlog_options: t.Port[p.StructlogOptions] | None = m.Field(
            default=None,
            exclude=True,
            description=(
                "Optional native Core logging composition for this application."
            ),
        )


__all__: list[str] = ["FlextCliModelsBaseRuntimeStatus"]
