"""Model-backed commands of the CLI service, composed from ``_model``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli.services._cli._model import (
    FlextCliCliModelCommands,
    FlextCliCliModelOptions,
)


class FlextCliCliModel(FlextCliCliModelCommands, FlextCliCliModelOptions):
    """Command options and commands derived from a request model."""


__all__: list[str] = ["FlextCliCliModel"]
