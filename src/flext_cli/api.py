"""Public API facade for flext-cli.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence
from typing import TYPE_CHECKING

from flext_cli.services import (
    FlextCliAuth,
    FlextCliCli,
    FlextCliCommonParams,
    FlextCliDocx,
    FlextCliFileTools,
    FlextCliFormatters,
    FlextCliPipeline,
    FlextCliPptx,
    FlextCliPrompts,
    FlextCliRuntime,
    FlextCliTables,
    FlextCliXlsx,
)


class FlextCli(
    FlextCliAuth,
    FlextCliCli,
    FlextCliCommonParams,
    FlextCliDocx,
    FlextCliFileTools,
    FlextCliFormatters,
    FlextCliPipeline,
    FlextCliPrompts,
    FlextCliPptx,
    FlextCliRuntime,
    FlextCliTables,
    FlextCliXlsx,
):
    """Coordinate CLI operations through one explicit service composition root."""


if TYPE_CHECKING:
    cli: FlextCli


def __getattr__(name: str) -> FlextCli:
    """Resolve the cli singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "cli":
        return FlextCli.fetch_global()
    raise AttributeError(name)


__all__: MutableSequence[str] = ["FlextCli", "cli"]
