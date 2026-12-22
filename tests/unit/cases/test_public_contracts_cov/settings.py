"""Public contract coverage tests for the flext-cli facade and models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pydantic_settings import BaseSettings
from typing_extensions import TypeForm

import flext_cli
import tests


class TestsFlextCliPublicContractsCoverageSettings:
    """Covers settings presets and the public facade."""

    @staticmethod
    def test_inherited_settings_preset_validates_and_round_trips() -> None:
        """The CLI model facade inherits a functioning settings preset."""
        instance = BaseSettings()
        adapter = tests.u.type_adapter(TypeForm(tests.t.PydanticBaseSettings))
        tests.tm.ok(adapter.validate_python(instance) is instance)
        restored = BaseSettings.model_validate_json(instance.model_dump_json())
        tests.tm.that(restored.model_dump(), eq=instance.model_dump())

    @staticmethod
    def test_inherited_settings_config_controls_environment_resolution() -> None:
        """Native settings configuration governs field resolution and overrides."""
        settings_config = tests.m.Tests.InheritedSettings.model_config
        prefix = settings_config.get("env_prefix")
        case_sensitive = settings_config.get("case_sensitive")
        prefix = tests.tm.not_none(prefix)
        case_sensitive = tests.tm.not_none(case_sensitive)
        with tests.u.Tests.env_vars_context(
            env_vars={
                f"{prefix}topic": "from-environment",
                f"{prefix}TOPIC": "from-uppercase",
            },
        ):
            resolved = tests.m.Tests.InheritedSettings()
            explicit = tests.m.Tests.InheritedSettings(topic="from-constructor")
        tests.tm.that(
            resolved.topic,
            eq="from-environment" if case_sensitive else "from-uppercase",
        )
        tests.tm.that(explicit.topic, eq="from-constructor")

    @staticmethod
    def test_public_facade_and_settings_contract() -> None:
        # NOTE (multi-agent): flat cli_* settings (§2.6) — fresh instances come
        # from ``settings.clone()`` and test-runtime detection lives in
        # ``u.Cli.cli_test_env`` (behavior moved off the settings model).
        """Verify that public facade and settings contract."""
        flext_cli.FlextCliSettings.reset_for_testing()

        fresh_settings = flext_cli.settings.clone()
        tests.tm.that(fresh_settings, is_=tests.p.Cli.Settings)
        tests.tm.fail(tests.u.Cli.cli_test_env(fresh_settings))

        shell_settings = flext_cli.settings.clone(cli_shell_command="pytest -k smoke")
        tests.tm.ok(tests.u.Cli.cli_test_env(shell_settings))

        pytest_settings = flext_cli.settings.clone(
            cli_pytest_current_test=(
                "tests/unit/test_public_contracts_cov.py::test_public_facade"
            ),
        )
        tests.tm.ok(tests.u.Cli.cli_test_env(pytest_settings))

        ci_settings = flext_cli.settings.clone(cli_ci=True)
        tests.tm.ok(tests.u.Cli.cli_test_env(ci_settings))

        flext_cli.FlextCliSettings.reset_for_testing()

        facade_result = flext_cli.cli.execute()

        tests.tm.ok(facade_result)
        tests.tm.that(
            facade_result.value.status, eq=(tests.c.Cli.ServiceStatus.OPERATIONAL)
        )
        tests.tm.that(facade_result.value.service, eq=tests.c.Cli.FLEXT_CLI)


__all__: list[str] = ["TestsFlextCliPublicContractsCoverageSettings"]
