# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_core import d, e, h, r, x

    from flext_cli.__version__ import (
        FlextCliVersion,
        __author__,
        __author_email__,
        __description__,
        __license__,
        __title__,
        __url__,
        __version__,
        __version_info__,
    )
    from flext_cli._config import FlextCliConfig, config
    from flext_cli._settings import FlextCliSettings, settings
    from flext_cli._utilities import FlextCliUtilitiesCli
    from flext_cli.api import FlextCli, cli
    from flext_cli.base import FlextCliServiceBase, s
    from flext_cli.cli import main
    from flext_cli.constants import FlextCliConstants, c
    from flext_cli.help_projection import FlextCliHelpProjection
    from flext_cli.markdown_parser import FlextCliMarkdownParser
    from flext_cli.models import FlextCliModels, m
    from flext_cli.protocols import FlextCliProtocols, p
    from flext_cli.report import report_command
    from flext_cli.schema_validator import FlextCliSchemaValidator
    from flext_cli.typings import FlextCliTypes, t
    from flext_cli.utilities import FlextCliUtilities, u


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCli": ".api",
    "FlextCliConfig": "._config",
    "FlextCliConstants": ".constants",
    "FlextCliHelpProjection": ".help_projection",
    "FlextCliMarkdownParser": ".markdown_parser",
    "FlextCliModels": ".models",
    "FlextCliProtocols": ".protocols",
    "FlextCliSchemaValidator": ".schema_validator",
    "FlextCliServiceBase": ".base",
    "FlextCliSettings": "._settings",
    "FlextCliTypes": ".typings",
    "FlextCliUtilities": ".utilities",
    "FlextCliUtilitiesCli": "._utilities",
    "FlextCliVersion": ".__version__",
    "__author__": ".__version__",
    "__author_email__": ".__version__",
    "__description__": ".__version__",
    "__license__": ".__version__",
    "__title__": ".__version__",
    "__url__": ".__version__",
    "__version__": ".__version__",
    "__version_info__": ".__version__",
    "c": ".constants",
    "cli": ".api",
    "config": "._config",
    "d": "flext_core",
    "e": "flext_core",
    "h": "flext_core",
    "m": ".models",
    "main": ".cli",
    "p": ".protocols",
    "r": "flext_core",
    "report_command": ".report",
    "s": ".base",
    "settings": "._settings",
    "t": ".typings",
    "u": ".utilities",
    "x": "flext_core",
}
__all__ = (
    "FlextCli",
    "FlextCliConfig",
    "FlextCliConstants",
    "FlextCliHelpProjection",
    "FlextCliMarkdownParser",
    "FlextCliModels",
    "FlextCliProtocols",
    "FlextCliSchemaValidator",
    "FlextCliServiceBase",
    "FlextCliSettings",
    "FlextCliTypes",
    "FlextCliUtilities",
    "FlextCliUtilitiesCli",
    "FlextCliVersion",
    "__author__",
    "__author_email__",
    "__description__",
    "__license__",
    "__title__",
    "__url__",
    "__version__",
    "__version_info__",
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
