"""Typer parameters of a command and the input errors they report.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from inspect import Parameter
from typing import TYPE_CHECKING

import typer
from flext_core import u
from typer.core import TyperCommand
from typer.models import OptionInfo

from flext_cli import c, e

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, MutableMapping
    from types import EllipsisType, GenericAlias
    from typing import Never

    from flext_cli import m, p, t


class FlextCliUtilitiesFrameworkParameters:
    """Build command parameters and read what the user supplied."""

    @staticmethod
    def framework_command_context_annotation() -> type:
        """Return the annotation under which Typer injects the command context.

        Returns:
            The framework context type a command parameter declares.

        """
        return typer.Context

    @staticmethod
    def framework_supplied_options(
        options: MutableMapping[str, t.Cli.CliValue],
        context_parameter: str,
    ) -> dict[str, t.Cli.CliValue]:
        """Pop the injected context and keep only the options the user supplied.

        A value Typer filled from its default stays out, so model validators
        that tell "given" from "default" keep working.

        Returns:
            The supplied options keyed by parameter name.

        Raises:
            TypeError: Typer did not inject the command context.

        """
        context = options.pop(context_parameter)
        if not isinstance(context, TyperCommand.context_class):
            msg = "Typer did not inject the command context"
            raise TypeError(msg)
        return {
            key: value
            for key, value in options.items()
            if (source := context.get_parameter_source(key)) is not None
            and source.name != c.Cli.PARAMETER_SOURCE_DEFAULT
        }

    @staticmethod
    def framework_option_spelling(parameter: Parameter) -> str | None:
        """Return the option spelling a user types for one command parameter.

        Returns:
            The first declared option name, or ``None`` for a non-option.

        """
        declared = parameter.default
        if isinstance(declared, OptionInfo) and declared.param_decls:
            return declared.param_decls[0].split("/")[0]
        return None

    @staticmethod
    def framework_reject_input(
        error: m.ValidationError,
        spellings: Mapping[str, str],
    ) -> Never:
        """Reject an input model Pydantic refused as a native Click usage error.

        Input validation of CLI arguments is a usage error: Click renders the
        usage line and one message naming the option as the user types it, and
        exits with its own usage code. Like Click itself, the first offending
        parameter is reported, by the rule it broke and never by the value typed,
        which may be a credential.

        Raises:
            BadParameter: Always.

        """
        details = error.errors(include_input=False)
        first = details[0]
        field = str(first["loc"][0]) if first["loc"] else ""
        hint = spellings.get(field)
        raise typer.BadParameter(
            "; ".join(
                detail["msg"]
                for detail in details
                if detail["loc"] and str(detail["loc"][0]) == field
            )
            or first["msg"],
            param_hint=f"'{hint}'" if hint else None,
        ) from error

    @staticmethod
    def framework_build_parameter(
        field_name: str,
        annotation: type | GenericAlias,
        spec: p.Cli.CliOptionSpec,
        *,
        json_annotation: t.Cli.RuntimeAnnotation | None = None,
        metavar: str | None = None,
    ) -> Parameter:
        """Build one inspect parameter with a private Typer option default.

        With ``json_annotation`` the option carries JSON text that Pydantic
        validates into that declared type while Click parses the argument, so
        malformed JSON or a schema mismatch is a usage error with its cause.
        The adapter is built only on parse; rendering help never builds it.
        ``metavar`` is the help type of an option Typer parses as text while
        the request model validates its declared type.

        Returns:
            The built parameter carrying the private option default.

        """
        option_default: t.Cli.CliValue | EllipsisType | None = (
            ... if spec.required else spec.default
        )

        option = OptionInfo(
            default=option_default,
            param_decls=list(spec.declarations),
            help=spec.help_text or None,
            parser=(
                None
                if json_annotation is None
                else FlextCliUtilitiesFrameworkParameters._json_parser(json_annotation)
            ),
            metavar=metavar
            if json_annotation is None
            else c.Cli.CLI_JSON_OPTION_METAVAR,
        )
        return Parameter(
            field_name,
            kind=Parameter.KEYWORD_ONLY,
            default=option,
            annotation=annotation,
        )

    @staticmethod
    def _json_parser(
        annotation: t.Cli.RuntimeAnnotation,
    ) -> Callable[[str], t.JsonPayload]:
        """Build the parse hook validating one JSON option into its declared type.

        The adapter is built only on parse; rendering help never builds it.

        Returns:
            The resulting parse hook carrying the declared annotation.

        """

        def parse(raw: str) -> t.JsonPayload:
            adapter: t.ValueAdapter[t.JsonPayload] = u.type_adapter(annotation)
            try:
                return adapter.validate_json(raw)
            except c.ValidationError as exc:
                # Click's parser hook discards a ValueError's text; the usage
                # error names each rule, never the typed value, and chains the
                # original.
                rules = "; ".join(
                    f"{issue['loc']}: {issue['msg']} [type={issue['type']}]"
                    for issue in e.validation_issues(exc)
                )
                raise typer.BadParameter(rules) from exc

        return parse


__all__: list[str] = ["FlextCliUtilitiesFrameworkParameters"]
