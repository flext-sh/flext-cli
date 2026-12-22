"""FLEXT CLI - Unified Typer abstraction service.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence
from inspect import Parameter, Signature
from typing import TYPE_CHECKING

import flext_cli
from flext_cli import t
from flext_cli.services import _cli
from flext_cli.services._cli import FlextCliCliCommandGroups

if TYPE_CHECKING:
    from flext_cli import p


class FlextCliCliModelCommands(FlextCliCliCommandGroups):
    """Builds commands from models."""

    @classmethod
    def model_command[M: t.Cli.ModelLike, TResult: t.JsonPayload](
        cls,
        model_cls: t.ModelClass[M],
        handler: p.Cli.ModelCommandHandler[M, TResult],
        settings: t.Cli.ModelLike | None = None,
    ) -> t.Cli.CliCommand[TResult]:
        """Build a Typer command directly from a Pydantic request model.

        A field marked ``exclude=True`` gets no option, so it must carry a
        default: a required excluded field raises ``TypeError`` at build time.
        Input the model rejects is a usage error: Click reports it with the
        option spelling and exits with its usage code.

        Args:
            model_cls: Request model whose fields declare the options.
            handler: Callable receiving the parsed request model.
            settings: Optional model instance supplying current field values.

        Returns:
            The command preserving the handler's return type.

        """
        command: _cli.FlextCliCliModelOptions._ModelCommand[M, TResult] = (
            cls._ModelCommand(
                handler=handler,
                model_cls=model_cls,
                signature=cls._model_signature(model_cls, settings),
                settings=settings,
            )
        )
        return command

    @classmethod
    def _model_signature(
        cls,
        model_cls: t.ModelClass[t.Cli.ModelLike],
        settings: t.Cli.ModelLike | None,
    ) -> Signature:
        """Declare one keyword-only option per non-excluded request field.

        Returns:
            The option signature of the request model.

        Raises:
            TypeError: If an excluded field is required.

        """
        parameters: MutableSequence[Parameter] = []
        for field_name, field_info in model_cls.model_fields.items():
            if field_info.exclude is True:
                if field_info.is_required():
                    raise TypeError(
                        flext_cli.c.Cli.ERR_REQUIRED_EXCLUDED_FIELD_FMT.format(
                            model=model_cls.__name__,
                            field_name=field_name,
                        ),
                    )
                continue
            parameters.append(
                cls._build_model_parameter(field_name, field_info, settings),
            )
        return Signature(parameters, return_annotation=type(None))


__all__: list[str] = ["FlextCliCliModelCommands"]
