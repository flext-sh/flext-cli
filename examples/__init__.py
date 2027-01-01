# AUTO-GENERATED FILE — Regenerate with: make check
"""Examples package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_core import d, e, h, r, x

    from examples.authentication import ExamplesFlextCliAuthentication
    from examples.complete_integration import ExamplesFlextCliDataManager
    from examples.constants import ExamplesFlextCliConstants, c
    from examples.file_operations import ExamplesFlextCliFileOperations
    from examples.getting_started import ExamplesFlextCliGettingStarted
    from examples.models import ExamplesFlextCliModels, m
    from examples.output_formatting import ExamplesFlextCliOutputFormatting
    from examples.protocols import ExamplesFlextCliProtocols, p
    from examples.pydantic_driven_cli import ExamplesFlextCliPydanticDrivenCli
    from examples.settings_usage import ExamplesFlextCliSettings
    from examples.single_result_command import ExamplesFlextCliSingleResultCommand
    from examples.typings import ExamplesFlextCliTypes, t
    from examples.utilities import ExamplesFlextCliUtilities, u
    from flext_cli import cli, config, main, report_command, s, settings


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "ExamplesFlextCliAuthentication": ".authentication",
    "ExamplesFlextCliConstants": ".constants",
    "ExamplesFlextCliDataManager": ".complete_integration",
    "ExamplesFlextCliFileOperations": ".file_operations",
    "ExamplesFlextCliGettingStarted": ".getting_started",
    "ExamplesFlextCliModels": ".models",
    "ExamplesFlextCliOutputFormatting": ".output_formatting",
    "ExamplesFlextCliProtocols": ".protocols",
    "ExamplesFlextCliPydanticDrivenCli": ".pydantic_driven_cli",
    "ExamplesFlextCliSettings": ".settings_usage",
    "ExamplesFlextCliSingleResultCommand": ".single_result_command",
    "ExamplesFlextCliTypes": ".typings",
    "ExamplesFlextCliUtilities": ".utilities",
    "c": ".constants",
    "cli": "flext_cli",
    "config": "flext_cli",
    "d": "flext_core",
    "e": "flext_core",
    "h": "flext_core",
    "m": ".models",
    "main": "flext_cli",
    "p": ".protocols",
    "r": "flext_core",
    "report_command": "flext_cli",
    "s": "flext_cli",
    "settings": "flext_cli",
    "t": ".typings",
    "u": ".utilities",
    "x": "flext_core",
}
__all__ = (
    "ExamplesFlextCliAuthentication",
    "ExamplesFlextCliConstants",
    "ExamplesFlextCliDataManager",
    "ExamplesFlextCliFileOperations",
    "ExamplesFlextCliGettingStarted",
    "ExamplesFlextCliModels",
    "ExamplesFlextCliOutputFormatting",
    "ExamplesFlextCliProtocols",
    "ExamplesFlextCliPydanticDrivenCli",
    "ExamplesFlextCliSettings",
    "ExamplesFlextCliSingleResultCommand",
    "ExamplesFlextCliTypes",
    "ExamplesFlextCliUtilities",
    "c",
    "cli",
    "config",
    "d",
    "e",
    "h",
    "m",
    "main",
    "p",
    "r",
    "report_command",
    "s",
    "settings",
    "t",
    "u",
    "x",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
