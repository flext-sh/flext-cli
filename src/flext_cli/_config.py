"""FlextCliConfig — frozen config singleton for flext-cli (ADR-005 §7).

Model-backed: business rules live in ``config/*.yaml`` and are validated into
typed namespaces at singleton construction. Access is
``config.Cli.<key>`` / ``config.ProcessIsolation.<key>`` — never a model-less
dict subscript (§2.2/§2.4).

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Annotated

from flext_core import FlextConfig

from flext_cli import m
from flext_cli._models import FlextCliModelsConfig


class FlextCliConfig(FlextConfig):
    """Cli config auto-loaded from ``config/*.yaml`` and validated via models."""

    Cli: Annotated[
        FlextCliModelsConfig.Cli,
        m.Field(description="CLI identity metadata from ``config/cli.yaml``."),
    ]

    ProcessIsolation: Annotated[
        FlextCliModelsConfig.ProcessIsolation,
        m.Field(description="Native read-only reference import policy."),
    ]


# The public singleton keeps its type through circular facade analysis.
config: FlextCliConfig
"""The process-wide frozen config singleton; resolved on first read."""


def __getattr__(name: str) -> FlextCliConfig:
    """Resolve the published config singleton on first access.

    Nothing is instantiated at import: this module owns the lazy entry and
    calls ``fetch_global`` when the name is read (ADR-016 singleton axiom).

    Returns:
        The frozen config singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "config":
        return FlextCliConfig.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextCliConfig", "config"]
