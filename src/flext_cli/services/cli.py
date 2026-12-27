"""FLEXT CLI - Unified Typer abstraction service.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from inspect import Signature

from flext_core import FlextContainer

from flext_cli import c, m, p, r, s, u
from flext_cli.services._cli import FlextCliCliServiceRoutes


class FlextCliCli(s[p.Cli.RuntimeStatus], FlextCliCliServiceRoutes):
    """Public facade for FlextCliCli."""

    def _apply_common_params_to_config(self, params: p.Cli.CliParamsConfig) -> bool:
        """Apply validated options and rebind the existing runtime.

        Returns:
            True after the application adopts the settings.

        """
        applied = u.Cli.params_apply(self.settings, params)
        if applied.failure:
            self._exit_failure(r[bool].from_failure(applied))
        u.configure_structlog(
            settings=self.structlog_options,
            runtime_settings=applied.value,
        )
        current = self._get_runtime()
        self._runtime = FlextContainer.build_service_runtime(
            m.RuntimeBootstrapOptions(
                settings=applied.value,
                container=current.container,
                context=current.context,
                dispatcher=current.dispatcher,
                logger=current.logger if current.logger_injected else None,
                logging_options=self.structlog_options,
            ),
        )
        return True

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
        app = u.Cli.framework_create_app(
            name=name,
            help_text=help_text,
            add_completion=add_completion,
        )

        fields = m.Cli.CliParamsConfig.model_fields
        parameters = [
            self._build_model_parameter(name, fields[name], None)
            for name in c.Cli.CLI_GLOBAL_PARAM_FIELDS
        ]
        global_callback = self._ModelCommand(
            handler=self._apply_common_params_to_config,
            model_cls=m.Cli.CliParamsConfig,
            signature=Signature(parameters, return_annotation=bool),
        )
        u.Cli.framework_register_callback(app, global_callback)
        return app


__all__: list[str] = ["FlextCliCli"]
