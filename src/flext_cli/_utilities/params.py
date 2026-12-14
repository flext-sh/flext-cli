"""CLI params helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence

from flext_core import r, u

import flext_cli
from flext_cli import _utilities, t


class FlextCliUtilitiesParams:
    """Parameter resolution and application helpers for CLI settings."""

    @staticmethod
    def params_resolve(
        params: flext_cli.p.Cli.CliParamsConfig | None,
        kwargs: t.Cli.CliParamKwargs,
    ) -> flext_cli.p.Cli.CliParamsConfig:
        """Resolve explicit params and kwargs into one validated model.

        Returns:
            The resulting ``m.Cli.CliParamsConfig``.

        """
        kwargs_model = flext_cli.m.Cli.CliParamsConfig.model_validate(kwargs)
        if params is None:
            return kwargs_model
        if not isinstance(params, flext_cli.m.Cli.CliParamsConfig):
            return kwargs_model
        return params.model_copy(update=kwargs_model.model_dump(exclude_none=True))

    @staticmethod
    def _params_set_bool(
        settings: flext_cli.p.Cli.Settings,
        params: flext_cli.p.Cli.CliParamsConfig,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.Settings]:
        """Apply Core policy and the independent CLI display booleans.

        Returns:
            The resulting ``p.Result[p.Cli.Settings]``.

        """
        cli_update: t.MutableBoolMapping = {}
        for field in ("verbose", "quiet", "no_color"):
            value = getattr(params, field, None)
            if value is not None:
                cli_update[f"cli_{field}"] = value
        return FlextCliUtilitiesParams._params_set_log_level(settings, params).map(
            lambda resolved: resolved.clone(**cli_update) if cli_update else resolved,
        )

    @staticmethod
    def _params_set_log_level(
        settings: flext_cli.p.Cli.Settings,
        params: flext_cli.p.Cli.CliParamsConfig,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.Settings]:
        """Resolve optional logging flags through the canonical Core policy.

        Returns:
            The resulting ``p.Result[p.Cli.Settings]``.

        Raises:
            TypeError: If the resolved settings break the CLI settings contract.

        """
        if params.log_level is None and params.debug is None and params.trace is None:
            return r[flext_cli.p.Cli.Settings].ok(settings)
        try:
            resolved = u.resolve_logging_settings(
                runtime_settings=settings,
                log_level=params.log_level,
                debug=params.debug,
                trace=params.trace,
            )
        except (flext_cli.c.ValidationError, ValueError) as exc:
            return r[flext_cli.p.Cli.Settings].fail(str(exc), exception=exc)
        if not isinstance(resolved, flext_cli.p.Cli.Settings):
            msg = "Resolved logging settings do not satisfy the CLI settings contract"
            raise TypeError(msg)
        return r[flext_cli.p.Cli.Settings].ok(resolved)

    @staticmethod
    def _params_set_format(
        settings: flext_cli.p.Cli.Settings,
        params: flext_cli.p.Cli.CliParamsConfig,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.Settings]:
        """Set output/log format values with canonical validation helpers.

        Returns:
            The resulting ``p.Result[p.Cli.Settings]``.

        """
        next_config = settings
        if params.log_format is not None:
            try:
                log_verbosity = flext_cli.c.Cli.LogVerbosity(params.log_format.lower())
            except ValueError:
                valid = ", ".join(flext_cli.c.Cli.CLI_VALID_LOG_FORMATS)
                return r[flext_cli.p.Cli.Settings].fail(
                    flext_cli.c.Cli.CLI_PARAM_ERR_INVALID_WITH_VALID_FMT.format(
                        field_label="log format",
                        field_value=params.log_format,
                        valid_values=valid,
                    ),
                )
            next_config = next_config.clone(cli_log_verbosity=str(log_verbosity))
        if params.output_format is not None:
            validated_result = _utilities.FlextCliUtilitiesValidation.validate_format(
                params.output_format,
            )
            if validated_result.failure:
                valid = ", ".join(flext_cli.c.Cli.OUTPUT_FORMATS)
                return r[flext_cli.p.Cli.Settings].fail(
                    flext_cli.c.Cli.CLI_PARAM_ERR_INVALID_WITH_VALID_FMT.format(
                        field_label="output format",
                        field_value=params.output_format,
                        valid_values=valid,
                    ),
                )
            next_config = next_config.clone(cli_output_format=validated_result.value)
        return r[flext_cli.p.Cli.Settings].ok(next_config)

    @staticmethod
    def params_apply(
        settings: flext_cli.p.Cli.Settings,
        params: flext_cli.p.Cli.CliParamsConfig,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.Settings]:
        """Apply all parameter-setting stages to one settings model.

        Returns:
            The resulting ``p.Result[p.Cli.Settings]``.

        """
        return FlextCliUtilitiesParams._params_set_bool(settings, params).flat_map(
            lambda updated_config: FlextCliUtilitiesParams._params_set_format(
                updated_config,
                params,
            ),
        )


__all__: MutableSequence[str] = ["FlextCliUtilitiesParams"]
