"""Public API facade for flext-cli.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence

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


cli: FlextCli


def __getattr__(name: str) -> FlextCli:
    """Resolve the process-wide facade singleton only when it is read.

    Returns:
        The fetched ``FlextCli`` singleton for the ``cli`` name.

    Raises:
        AttributeError: For any other name.

    """
    if name != "cli":
        raise AttributeError(name)
    return FlextCli.fetch_global()


__all__: MutableSequence[str] = ["FlextCli", "cli"]
