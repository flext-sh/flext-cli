# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from examples import (
        ExamplesFlextCliAuthentication,
        ExamplesFlextCliConstants,
        ExamplesFlextCliDataManager,
        ExamplesFlextCliFileOperations,
        ExamplesFlextCliGettingStarted,
        ExamplesFlextCliModels,
        ExamplesFlextCliOutputFormatting,
        ExamplesFlextCliProtocols,
        ExamplesFlextCliPydanticDrivenCli,
        ExamplesFlextCliSettings,
        ExamplesFlextCliSingleResultCommand,
        ExamplesFlextCliTypes,
        ExamplesFlextCliUtilities,
        cli,
        config,
        main,
        settings,
    )
    from flext_core import d, e, h, r, x
    from flext_tests import td, tf, tk, tm

    from flext_cli import (
        FlextCli,
        FlextCliConfig,
        FlextCliConstants,
        FlextCliModels,
        FlextCliProtocols,
        FlextCliServiceBase,
        FlextCliSettings,
        FlextCliTypes,
        FlextCliUtilities,
        FlextCliUtilitiesCli,
        FlextCliVersion,
    )
    from tests._constants import (
        TestsFlextCliConstantsCore,
        TestsFlextCliConstantsPart01,
        TestsFlextCliConstantsRulesOptions,
        TestsFlextCliConstantsYamlOutput,
    )
    from tests._models import (
        TestsFlextCliModelsCli,
        TestsFlextCliModelsPart01,
        TestsFlextCliModelsRuntime,
    )
    from tests._protocols import (
        TestsFlextCliProtocolsTestsCli,
        TestsFlextCliProtocolsTestsRuntime,
    )
    from tests.base import TestsFlextCliServiceBase, s
    from tests.constants import TestsFlextCliConstants, c
    from tests.fixtures import TestsFlextCliProcessDeadlineHolder
    from tests.models import TestsFlextCliModels, m
    from tests.protocols import TestsFlextCliProtocols, p
    from tests.settings import TestsFlextCliSettings
    from tests.typings import TestsFlextCliTypes, t
    from tests.unit import (
        TestsFlextCliConfigDocumentIngress,
        TestsFlextCliRuntimeArgvVerbatim,
    )
    from tests.utilities import TestsFlextCliUtilities, u


__all__: tuple[str, ...] = (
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
    "FlextCli",
    "FlextCliConfig",
    "FlextCliConstants",
    "FlextCliModels",
    "FlextCliProtocols",
    "FlextCliServiceBase",
    "FlextCliSettings",
    "FlextCliTypes",
    "FlextCliUtilities",
    "FlextCliUtilitiesCli",
    "FlextCliVersion",
    "TestsFlextCliConfigDocumentIngress",
    "TestsFlextCliConstants",
    "TestsFlextCliConstantsCore",
    "TestsFlextCliConstantsPart01",
    "TestsFlextCliConstantsRulesOptions",
    "TestsFlextCliConstantsYamlOutput",
    "TestsFlextCliModels",
    "TestsFlextCliModelsCli",
    "TestsFlextCliModelsPart01",
    "TestsFlextCliModelsRuntime",
    "TestsFlextCliProcessDeadlineHolder",
    "TestsFlextCliProtocols",
    "TestsFlextCliProtocolsTestsCli",
    "TestsFlextCliProtocolsTestsRuntime",
    "TestsFlextCliRuntimeArgvVerbatim",
    "TestsFlextCliServiceBase",
    "TestsFlextCliSettings",
    "TestsFlextCliTypes",
    "TestsFlextCliUtilities",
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
    "s",
    "settings",
    "t",
    "td",
    "tf",
    "tk",
    "tm",
    "u",
    "x",
)

install_lazy_exports(
    __name__,
    globals(),
    {
        "ExamplesFlextCliAuthentication": "examples",
        "ExamplesFlextCliConstants": "examples",
        "ExamplesFlextCliDataManager": "examples",
        "ExamplesFlextCliFileOperations": "examples",
        "ExamplesFlextCliGettingStarted": "examples",
        "ExamplesFlextCliModels": "examples",
        "ExamplesFlextCliOutputFormatting": "examples",
        "ExamplesFlextCliProtocols": "examples",
        "ExamplesFlextCliPydanticDrivenCli": "examples",
        "ExamplesFlextCliSettings": "examples",
        "ExamplesFlextCliSingleResultCommand": "examples",
        "ExamplesFlextCliTypes": "examples",
        "ExamplesFlextCliUtilities": "examples",
        "FlextCli": "flext_cli",
        "FlextCliConfig": "flext_cli",
        "FlextCliConstants": "flext_cli",
        "FlextCliModels": "flext_cli",
        "FlextCliProtocols": "flext_cli",
        "FlextCliServiceBase": "flext_cli",
        "FlextCliSettings": "flext_cli",
        "FlextCliTypes": "flext_cli",
        "FlextCliUtilities": "flext_cli",
        "FlextCliUtilitiesCli": "flext_cli",
        "FlextCliVersion": "flext_cli",
        "TestsFlextCliConfigDocumentIngress": ".unit",
        "TestsFlextCliConstants": ".constants",
        "TestsFlextCliConstantsCore": "._constants",
        "TestsFlextCliConstantsPart01": "._constants",
        "TestsFlextCliConstantsRulesOptions": "._constants",
        "TestsFlextCliConstantsYamlOutput": "._constants",
        "TestsFlextCliModels": ".models",
        "TestsFlextCliModelsCli": "._models",
        "TestsFlextCliModelsPart01": "._models",
        "TestsFlextCliModelsRuntime": "._models",
        "TestsFlextCliProcessDeadlineHolder": ".fixtures",
        "TestsFlextCliProtocols": ".protocols",
        "TestsFlextCliProtocolsTestsCli": "._protocols",
        "TestsFlextCliProtocolsTestsRuntime": "._protocols",
        "TestsFlextCliRuntimeArgvVerbatim": ".unit",
        "TestsFlextCliServiceBase": ".base",
        "TestsFlextCliSettings": ".settings",
        "TestsFlextCliTypes": ".typings",
        "TestsFlextCliUtilities": ".utilities",
        "c": ".constants",
        "cli": "examples",
        "config": "examples",
        "d": "flext_core",
        "e": "flext_core",
        "h": "flext_core",
        "m": ".models",
        "main": "examples",
        "p": ".protocols",
        "r": "flext_core",
        "s": ".base",
        "settings": "examples",
        "t": ".typings",
        "td": "flext_tests",
        "tf": "flext_tests",
        "tk": "flext_tests",
        "tm": "flext_tests",
        "u": ".utilities",
        "x": "flext_core",
    },
    public_exports=__all__,
)
