"""FLEXT CLI Settings behavioral tests.

Exercises the observable public contract of ``FlextCliSettings`` and the
canonical ``settings`` singleton: flat scalar defaults (§2.6), the
``u.Cli.cli_test_env`` truth table, partial ``model_validate`` state
application, ``model_dump`` shape, and the ``fetch_global`` singleton /
``reset_for_testing`` isolation contracts.

Modules tested: flext_cli.FlextCliSettings, flext_cli.settings

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

import sys

import pytest

import flext_cli
import tests
from tests import c, t


class TestsFlextCliSettingsUnit:
    """Observable behavior of the flat CLI settings contract.

    Class name retains the ``Unit`` suffix because the canonical
    ``TestsFlextCliSettings`` symbol is already owned by ``tests/settings.py``
    and this name is registered in the (read-only) tests export registries.
    """

    @staticmethod
    def test_settings_read_environment_on_first_access() -> None:
        """Loading the class must not freeze settings before the first read."""
        probe = (
            "import os\n"
            "os.environ['FLEXT_CLI_CLI_APP_NAME'] = 'before-import'\n"
            "from flext_cli import FlextCliSettings\n"
            "os.environ['FLEXT_CLI_CLI_APP_NAME'] = 'first-read'\n"
            "from flext_cli import settings\n"
            "print(settings.cli_app_name, settings is FlextCliSettings.fetch_global())"
        )
        output = tests.tm.ok(
            tests.u.Cli.run(
                [sys.executable, "-c", probe],
                tests.m.Cli.RunRequest(
                    timeout=int(flext_cli.settings.cli_process_heartbeat_seconds)
                ),
            ),
        )
        tests.tm.that(output.stdout.strip(), eq="first-read True")

    @staticmethod
    def test_settings_singleton_satisfies_contract() -> None:
        """The canonical settings singleton satisfies the Settings protocol."""
        resolved_settings = tests.tm.not_none(flext_cli.settings)
        tests.tm.that(resolved_settings, is_=tests.p.Cli.Settings)

    @staticmethod
    def test_fetch_global_returns_shared_singleton() -> None:
        """fetch_global returns the same process-wide instance each call."""
        tests.tm.that(
            flext_cli.FlextCliSettings.fetch_global()
            is flext_cli.FlextCliSettings.fetch_global(),
            eq=True,
        )

    @staticmethod
    @pytest.mark.parametrize(
        ("field_name", "expected"),
        [
            ("cli_verbose", False),
            ("cli_quiet", False),
            ("cli_no_color", False),
            ("cli_app_name", c.Cli.FLEXT_CLI),
            ("cli_log_verbosity", c.Cli.LogVerbosity.COMPACT.value),
            ("cli_output_format", c.Cli.OUTPUT_DEFAULT_FORMAT_TYPE.value),
            ("cli_ci", False),
            ("cli_config_file", None),
            ("cli_token_file", None),
        ],
    )
    def test_flat_default_field_state(
        field_name: str,
        expected: t.Scalar | None,
    ) -> None:
        """A freshly validated settings object exposes documented defaults."""
        built = flext_cli.FlextCliSettings.model_validate({})
        tests.tm.that(getattr(built, field_name), eq=expected)

    @staticmethod
    def test_top_level_debug_uses_declared_default() -> None:
        """The inherited flag follows its declared settings owner."""
        tests.tm.that(
            flext_cli.FlextCliSettings.model_validate({}).debug,
            eq=flext_cli.FlextCliSettings.model_fields["debug"].default,
        )

    @staticmethod
    @pytest.mark.parametrize(
        ("pytest_current_test", "shell_command", "ci", "expected"),
        [
            (None, None, False, False),
            ("tests/unit/test_settings.py::case", None, False, True),
            (None, "poetry run pytest -q", False, True),
            (None, "PYTEST wrapper", False, True),
            (None, "make lint", False, False),
            (None, None, True, True),
            ("case", "make lint", True, True),
        ],
    )
    def test_cli_test_env_truth_table(
        pytest_current_test: str | None,
        shell_command: str | None,
        *,
        ci: bool,
        expected: bool,
    ) -> None:
        """cli_test_env is true iff pytest markers or CI mode are present."""
        built: tests.p.Cli.Settings = flext_cli.FlextCliSettings.model_validate({
            "cli_pytest_current_test": pytest_current_test,
            "cli_shell_command": shell_command,
            "cli_ci": ci,
        })
        tests.tm.that(tests.u.Cli.cli_test_env(built), eq=expected)

    @staticmethod
    @pytest.mark.parametrize("level", list(c.LogLevel))
    def test_inherited_log_level_preserves_each_level(level: c.LogLevel) -> None:
        """Every level round-trips through the inherited Core setting."""
        built = flext_cli.settings.clone(log_level=level.value)
        tests.tm.that(built.log_level, eq=level.value)

    @staticmethod
    @pytest.mark.parametrize("verbosity", list(c.Cli.LogVerbosity))
    def test_log_verbosity_preserves_each_mode(
        verbosity: c.Cli.LogVerbosity,
    ) -> None:
        """Every declared log verbosity mode is retained as public state."""
        built = flext_cli.FlextCliSettings.model_validate({
            "cli_log_verbosity": verbosity.value
        })
        tests.tm.that(built.cli_log_verbosity, eq=verbosity.value)

    @staticmethod
    def test_model_validate_applies_flat_overrides() -> None:
        """Partial model_validate applies flat overrides onto defaults."""
        built: tests.p.Cli.Settings = flext_cli.FlextCliSettings.model_validate({
            "cli_verbose": True,
            "cli_ci": True,
        })
        tests.tm.ok(built.cli_verbose)
        tests.tm.ok(built.cli_ci)
        tests.tm.ok(tests.u.Cli.cli_test_env(built))

    @staticmethod
    def test_model_validate_ignores_unknown_fields() -> None:
        """Unknown keys are ignored (extra=ignore) and defaults survive."""
        built = flext_cli.FlextCliSettings.model_validate({"cli_unknown_field": "x"})
        tests.tm.that(built.cli_app_name, eq=c.Cli.FLEXT_CLI)
        tests.tm.fail(hasattr(built, "cli_unknown_field"))

    @staticmethod
    def test_model_dump_exposes_flat_scalar_fields() -> None:
        """model_dump surfaces the flat cli_* fields without a nested branch."""
        dumped = flext_cli.FlextCliSettings.model_validate({}).model_dump()
        tests.tm.that(dumped, is_=dict)
        tests.tm.that(dumped, has="cli_verbose")
        tests.tm.that(dumped, has="log_level")
        tests.tm.that(dumped, has="cli_output_format")
        tests.tm.fail("Cli" in dumped)

    @staticmethod
    def test_clone_yields_distinct_equal_instance() -> None:
        """Clone produces an independent object equal to its source."""
        source = flext_cli.FlextCliSettings.model_validate({})
        cloned = source.clone()
        tests.tm.ok(cloned == source)
        tests.tm.ok(cloned is not source)

    @staticmethod
    def test_reset_for_testing_restores_usable_defaults() -> None:
        """After reset, fetch_global rebuilds a settings object with defaults."""
        flext_cli.FlextCliSettings.reset_for_testing()
        rebuilt = flext_cli.FlextCliSettings.fetch_global()
        rebuilt = tests.tm.not_none(rebuilt)
        tests.tm.fail(rebuilt.cli_verbose)
        tests.tm.that(rebuilt.cli_app_name, eq=c.Cli.FLEXT_CLI)
