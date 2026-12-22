"""FLEXT CLI - Unified Typer abstraction service.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence
from inspect import Signature

from flext_core import FlextContainer

import flext_cli
from flext_cli import p, s, services
from flext_cli.services._cli import FlextCliCliServiceRoutes


class FlextCliCli(s[p.Cli.RuntimeStatus], FlextCliCliServiceRoutes):
    """Public facade for FlextCliCli."""

    def _apply_common_params_to_config(self, *, params: p.Cli.CliParamsConfig) -> None:
        """Validate optional overrides before electing this application's runtime."""
        applied = services.FlextCliCommonParams.apply_to_config(
            self.settings, params=params
        )
        if applied.failure:
            self._exit_failure(flext_cli.r[bool].from_failure(applied))
        flext_cli.u.configure_structlog(
            settings=self.structlog_options,
            runtime_settings=applied.value,
        )
        self._apply_updated_settings(applied.value)

    def _apply_updated_settings(self, updated_settings: p.Cli.Settings) -> None:
        """Rebind the existing DI scope without replacing settings singletons."""
        current = self._get_runtime()
        self._runtime = FlextContainer.build_service_runtime(
            flext_cli.m.RuntimeBootstrapOptions(
                settings=updated_settings,
                container=current.container,
                context=current.context,
                dispatcher=current.dispatcher,
                logger=current.logger if current.logger_injected else None,
                logging_options=self.structlog_options,
            ),
        )

    @staticmethod
    def select_route[*Fields](
        routes: tuple[tuple[str, *Fields], ...],
        command: str,
    ) -> tuple[str, *Fields] | None:
        """Select a declared route before building callbacks or signatures.

        Returns:
            The matching declaration, or None for native help and error handling.

        """
        return next((route for route in routes if route[0] == command), None)

    def create_app_with_common_params(
        self,
        *,
        name: str,
        help_text: str,
        add_completion: bool = True,
    ) -> p.Cli.Application:
        """Create a Typer app whose optional flags configure its injected runtime.

        Args:
            name: Application name shown in help output.
            help_text: Application help text.
            add_completion: Whether the completion command is registered.

        Returns:
            The resulting ``p.Cli.Application``.

        """
        app = flext_cli.u.Cli.framework_create_app(
            name=name,
            help_text=help_text,
            add_completion=add_completion,
        )

        def apply_common_params(params: p.Cli.CliParamsConfig) -> bool:
            self._apply_common_params_to_config(params=params)
            return True

        parameters: MutableSequence[flext_cli.t.Cli.CommandParameter] = []
        for field_name in flext_cli.c.Cli.CLI_GLOBAL_PARAM_FIELDS:
            parameter = self._build_model_parameter(
                field_name,
                flext_cli.m.Cli.CliParamsConfig.model_fields[field_name],
                None,
            )
            parameters.append(parameter)
        global_callback = self._ModelCommand(
            handler=apply_common_params,
            model_cls=flext_cli.m.Cli.CliParamsConfig,
            signature=Signature(parameters, return_annotation=bool),
        )
        flext_cli.u.Cli.framework_register_callback(app, global_callback)
        return app


__all__: list[str] = ["FlextCliCli"]
