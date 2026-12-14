"""Behavioral contract tests for the ``u.Cli.params_*`` helpers.

Asserts observable public behavior only: returned models, ``r[T]`` success/
failure outcomes and error messages, and settings state read through the public
API. No private attributes, no internal-collaborator spying, no patching.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import pytest

import flext_cli
import tests
from tests import c


class TestsFlextCliParams:
    """Public contract of the CLI parameter resolution/application helpers."""

    # -- params_resolve -----------------------------------------------------

    @staticmethod
    def test_resolve_merges_model_with_kwargs() -> None:
        """Verify that resolve merges model with kwargs."""
        params = tests.m.Cli.CliParamsConfig(debug=True)
        resolved = tests.u.Cli.params_resolve(params, {"verbose": True})
        tests.tm.that(resolved, is_=tests.m.Cli.CliParamsConfig)
        tests.tm.that(resolved.debug, eq=True)
        tests.tm.that(resolved.verbose, eq=True)

    @staticmethod
    def test_resolve_with_none_params_uses_kwargs_only() -> None:
        """Verify that resolve with none params uses kwargs only."""
        resolved = tests.u.Cli.params_resolve(None, {"quiet": True})
        tests.tm.that(resolved, is_=tests.m.Cli.CliParamsConfig)
        tests.tm.that(resolved.quiet, eq=True)

    @staticmethod
    def test_resolve_kwargs_override_model_values() -> None:
        """Verify that resolve kwargs override model values."""
        params = tests.m.Cli.CliParamsConfig(debug=True)
        resolved = tests.u.Cli.params_resolve(params, {"debug": False})
        tests.tm.that(resolved.debug, eq=False)

    @staticmethod
    def test_resolve_is_idempotent_for_same_inputs() -> None:
        """Verify that resolve is idempotent for same inputs."""
        params = tests.m.Cli.CliParamsConfig(debug=True, verbose=True)
        first = tests.u.Cli.params_resolve(params, {})
        second = tests.u.Cli.params_resolve(params, {})
        tests.tm.that(first.model_dump(), eq=second.model_dump())

    # -- params_set_bool ----------------------------------------------------

    @staticmethod
    def test_set_bool_applies_root_and_cli_flags() -> None:
        """Verify that set bool applies root and cli flags."""
        current = flext_cli.settings.clone()
        params = tests.m.Cli.CliParamsConfig(
            debug=True,
            trace=True,
            verbose=True,
            quiet=True,
            no_color=True,
        )
        result = tests.u.Cli._params_set_bool(current, params)
        tests.tm.ok(result)
        updated = result.value
        tests.tm.ok(updated.debug)
        tests.tm.ok(updated.cli_verbose)
        tests.tm.ok(updated.cli_quiet)
        tests.tm.ok(updated.cli_no_color)

    @staticmethod
    def test_set_bool_trace_without_debug_is_independent() -> None:
        """Enable detail without changing the independent debug flag."""
        current = flext_cli.settings.clone(debug=False)
        params = tests.m.Cli.CliParamsConfig(trace=True)
        result = tests.u.Cli._params_set_bool(current, params)
        tests.tm.ok(result)
        tests.tm.ok(result.value.trace)
        tests.tm.that(result.value.debug, eq=current.debug)

    @staticmethod
    def test_set_bool_no_flags_returns_settings_unchanged() -> None:
        """Verify that set bool no flags returns settings unchanged."""
        current = flext_cli.settings.clone()
        result = tests.u.Cli._params_set_bool(current, tests.m.Cli.CliParamsConfig())
        tests.tm.ok(result)
        tests.tm.ok(result.value.debug is current.debug)
        tests.tm.ok(result.value.cli_verbose is current.cli_verbose)

    # -- params_set_log_level ----------------------------------------------

    @staticmethod
    @pytest.mark.parametrize("level", list(c.LogLevel))
    def test_set_log_level_applies_valid_level(level: c.LogLevel) -> None:
        """Verify that set log level applies valid level."""
        current = flext_cli.settings.clone()
        params = tests.m.Cli.CliParamsConfig(log_level=level)
        result = tests.u.Cli._params_set_log_level(current, params)
        tests.tm.ok(result)
        tests.tm.that(result.value.log_level, eq=level)

    @staticmethod
    def test_set_log_level_none_returns_settings_unchanged() -> None:
        """Verify that set log level none returns settings unchanged."""
        current = flext_cli.settings.clone()
        result = tests.u.Cli._params_set_log_level(
            current, tests.m.Cli.CliParamsConfig()
        )
        tests.tm.ok(result)
        expected = tests.u.resolve_logging_settings(runtime_settings=current)
        tests.tm.that(result.value.log_level, eq=expected.log_level)

    @staticmethod
    def test_set_log_level_invalid_retains_canonical_cause() -> None:
        """Invalid logging input preserves the Core validation failure."""
        current = flext_cli.settings.clone()
        params = tests.m.Cli.CliParamsConfig(log_level="BOGUS")
        result = tests.u.Cli._params_set_log_level(current, params)
        tests.tm.fail(result)
        tests.tm.that(result.exception, is_=ValueError)
        tests.tm.that(result.error, eq=str(result.exception))

    # -- params_set_format --------------------------------------------------

    @staticmethod
    @pytest.mark.parametrize("log_format", ["compact", "detailed", "full"])
    def test_set_format_applies_valid_log_format(log_format: str) -> None:
        """Verify that set format applies valid log format."""
        current = flext_cli.settings.clone()
        params = tests.m.Cli.CliParamsConfig(log_format=log_format)
        result = tests.u.Cli._params_set_format(current, params)
        tests.tm.ok(result)
        tests.tm.that(result.value.cli_log_verbosity, eq=log_format)

    @staticmethod
    @pytest.mark.parametrize(
        "output_format",
        ["json", "yaml", "csv", "table", "plain", "xml", "text"],
    )
    def test_set_format_applies_valid_output_format(output_format: str) -> None:
        """Verify that set format applies valid output format."""
        current = flext_cli.settings.clone()
        params = tests.m.Cli.CliParamsConfig(output_format=output_format)
        result = tests.u.Cli._params_set_format(current, params)
        tests.tm.ok(result)
        tests.tm.that(result.value.cli_output_format, eq=output_format)

    @staticmethod
    def test_set_format_none_returns_settings_unchanged() -> None:
        """Verify that set format none returns settings unchanged."""
        current = flext_cli.settings.clone()
        result = tests.u.Cli._params_set_format(current, tests.m.Cli.CliParamsConfig())
        tests.tm.ok(result)
        tests.tm.that(result.value.cli_log_verbosity, eq=current.cli_log_verbosity)
        tests.tm.that(result.value.cli_output_format, eq=current.cli_output_format)

    @staticmethod
    def test_set_format_invalid_log_format_fails() -> None:
        """Verify that set format invalid log format fails."""
        current = flext_cli.settings.clone()
        params = tests.m.Cli.CliParamsConfig(log_format="BAD")
        result = tests.u.Cli._params_set_format(current, params)
        tests.tm.fail(result)
        expected = c.Cli.CLI_PARAM_ERR_INVALID_WITH_VALID_FMT.format(
            field_label="log format",
            field_value="BAD",
            valid_values=", ".join(c.Cli.CLI_VALID_LOG_FORMATS),
        )
        tests.tm.that(result.error, eq=expected)

    @staticmethod
    def test_set_format_invalid_output_format_fails() -> None:
        """Verify that set format invalid output format fails."""
        current = flext_cli.settings.clone()
        params = tests.m.Cli.CliParamsConfig(output_format="BAD")
        result = tests.u.Cli._params_set_format(current, params)
        tests.tm.fail(result)
        expected = c.Cli.CLI_PARAM_ERR_INVALID_WITH_VALID_FMT.format(
            field_label="output format",
            field_value="BAD",
            valid_values=", ".join(c.Cli.OUTPUT_FORMATS),
        )
        tests.tm.that(result.error, eq=expected)

    # -- params_apply -------------------------------------------------------

    @staticmethod
    def test_apply_chains_all_stages_on_valid_params() -> None:
        """Verify that apply chains all stages on valid params."""
        current = flext_cli.settings.clone()
        params = tests.m.Cli.CliParamsConfig(
            debug=True,
            log_level="INFO",
            output_format="yaml",
            log_format="detailed",
        )
        result = tests.u.Cli.params_apply(current, params)
        tests.tm.ok(result)
        updated = result.value
        tests.tm.ok(updated.debug)
        tests.tm.that(updated.log_level, eq=params.log_level)
        tests.tm.that(updated.cli_output_format, eq="yaml")
        tests.tm.that(updated.cli_log_verbosity, eq="detailed")

    @staticmethod
    def test_apply_short_circuits_on_first_stage_failure() -> None:
        """Verify that apply short circuits on first stage failure."""
        current = flext_cli.settings.clone()
        before = current.model_dump()
        params = tests.m.Cli.CliParamsConfig(log_level="INVALID", verbose=True)
        result = tests.u.Cli.params_apply(current, params)
        tests.tm.fail(result)
        tests.tm.that(result.exception, is_=ValueError)
        tests.tm.that(current.model_dump(), eq=before)

    @staticmethod
    def test_apply_returns_result_type() -> None:
        """Verify that apply returns result type."""
        current = flext_cli.settings.clone()
        result = tests.u.Cli.params_apply(current, tests.m.Cli.CliParamsConfig())
        tests.tm.that(result, is_=tests.p.Result)
        tests.tm.ok(result)
