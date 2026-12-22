"""FLEXT CLI - Unified Typer abstraction service.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from inspect import Parameter, Signature
from types import GenericAlias
from typing import Never, cast, get_origin

import flext_cli
from flext_cli import p, t, u


class FlextCliCliModelOptions:
    """Derives command options from model fields."""

    class _ModelCommand[M: t.Cli.ModelLike, TResult: t.JsonPayload]:
        """Callable wrapper with explicit signature for Typer introspection.

        Note: __annotations__ uses MutableMapping[str, type] because Typer reads
        it via inspect at runtime. __call__ uses t.Scalar kwargs because Typer
        may pass scalar values or repeated option lists.
        """

        __name__: str
        __signature__: Signature
        _handler: p.Cli.ModelCommandHandler[M, TResult]
        _model_cls: t.ModelClass[M]
        _settings: t.Cli.ModelLike | None
        _spellings: Mapping[str, str]

        def __init__(
            self,
            *,
            handler: p.Cli.ModelCommandHandler[M, TResult],
            model_cls: t.ModelClass[M],
            signature: Signature,
            settings: t.Cli.ModelLike | None = None,
        ) -> None:
            self.__name__ = getattr(handler, "__name__", model_cls.__name__)
            # Typer injects its click context into a parameter annotated with
            # the framework context; __call__ reads each option's source.
            context_annotation = u.Cli.framework_command_context_annotation()
            options = tuple(signature.parameters.values())
            self.__signature__ = signature.replace(
                parameters=(
                    *options,
                    Parameter(
                        flext_cli.c.Cli.MODEL_COMMAND_CONTEXT_PARAMETER,
                        Parameter.KEYWORD_ONLY,
                        annotation=context_annotation,
                    ),
                ),
            )
            # Typer reads the injected context through __annotations__ as well
            # as the signature; the command owns both so no caller drops it.
            self.__annotations__ = {
                **{option.name: option.annotation for option in options},
                "return": signature.return_annotation,
                flext_cli.c.Cli.MODEL_COMMAND_CONTEXT_PARAMETER: context_annotation,
            }
            self._handler = handler
            self._model_cls = model_cls
            self._settings = settings
            self._spellings = {
                option.name: spelling
                for option in options
                if (spelling := u.Cli.framework_option_spelling(option)) is not None
            }

        @staticmethod
        def _tuple_annotated(annotation: object) -> bool:
            origin = get_origin(annotation)
            if origin is None:
                return False
            if origin is tuple:
                return True
            value = getattr(origin, "__value__", None)
            return value is not None and get_origin(value) is tuple

        def __call__(self, **kwargs: t.Cli.CliValue) -> TResult:
            # Typer passes each option under its parameter (field) name, so an
            # aliased field must validate by name as well as by alias. Input the
            # model rejects is a native Click usage error (exit code 2).
            # Only given values reach the model: options the user supplied and
            # values the settings instance set explicitly. A value Typer filled
            # from the model's own default stays out of model_fields_set, so
            # validators that tell "given" from "default" keep working.
            supplied = u.Cli.framework_supplied_options(
                kwargs, flext_cli.c.Cli.MODEL_COMMAND_CONTEXT_PARAMETER
            )
            fields = self._model_cls.model_fields
            if self._settings is not None:
                given = self._settings.model_dump(
                    include=set(fields).difference(supplied), exclude_unset=True
                )
                supplied = {**given, **supplied}
            values = {
                key: tuple(value)
                if isinstance(value, list)
                and (field := fields.get(key)) is not None
                and self._tuple_annotated(u.Cli.field_annotation(key, field))
                else value
                for key, value in supplied.items()
            }
            # Typer hands Path, number and enum options over as the text typed
            # (u.Cli.option_carrier); the model is their one validator and
            # coerces that text even when it is strict (aihub-vkb1j.25).
            try:
                model = self._model_cls.model_validate(
                    values, by_name=True, strict=False
                )
            except flext_cli.m.ValidationError as exc:
                u.Cli.framework_reject_input(
                    exc,
                    self._spellings,
                    hide_input=bool(
                        self._model_cls.model_config.get("hide_input_in_errors")
                    ),
                )
            return self._handler(model)

    @staticmethod
    def _exit_failure[TResult](result: p.Result[TResult]) -> Never:
        """Exit non-zero, rendering the failure only for a direct invocation."""
        u.Cli.framework_exit_result(result)
        u.Cli.commands_emit_result_error(result)
        u.Cli.framework_exit(flext_cli.c.Cli.EXIT_CODE_FAILURE)

    @classmethod
    def model_option_spec(
        cls,
        field_name: str,
        field_info: t.FieldInfo,
        settings: t.Cli.ModelLike | None,
    ) -> tuple[p.Cli.OptionSpec, type | GenericAlias]:
        """Build the public CLI option specification of a Pydantic field.

        Args:
            field_name: Declared name of the Pydantic field.
            field_info: Field metadata driving option name, help, and default.
            settings: Optional model instance supplying current field values.

        Returns:
            The resulting ``tuple[p.Cli.OptionSpec, type | GenericAlias]``.

        """
        alias = getattr(field_info, "alias", None)
        cli_name = alias or field_name
        option_name = f"--{cli_name.replace('_', '-')}"
        extra_option_names = cls._validation_option_names(field_info, option_name)
        field_annotation = u.Cli.field_annotation(field_name, field_info)
        annotation = u.Cli.resolve_typer_annotation(field_annotation)
        json_annotation = (
            field_info.rebuild_annotation()
            if u.Cli.json_option(field_annotation)
            else None
        )
        help_text = getattr(field_info, "description", None) or ""
        if json_annotation is not None:
            help_text = f"{help_text} {flext_cli.c.Cli.CLI_JSON_OPTION_HELP}".strip()
        is_required = field_info.is_required()
        default_value: t.Cli.CliValue | None = (
            None
            if is_required
            else u.Cli.field_default(field_name, field_info, settings)
        )
        option_decls = [option_name, *extra_option_names]
        custom_param_decls = cls._custom_option_declarations(field_info)
        if annotation is bool and isinstance(default_value, bool):
            dashed_name = cli_name.replace("_", "-")
            option_decls = [f"--{dashed_name}/--no-{dashed_name}"]
        if custom_param_decls is not None:
            option_decls = custom_param_decls
        spec = flext_cli.m.Cli.OptionSpec(
            declarations=tuple(option_decls),
            help_text=help_text,
            default=default_value,
            required=is_required,
        )
        return spec, annotation

    @staticmethod
    def _validation_option_names(
        field_info: t.FieldInfo,
        option_name: str,
    ) -> list[str]:
        """Collect distinct string validation aliases in declaration order.

        Returns:
            Additional option names, excluding the canonical name.

        """
        extra_option_names: list[str] = []
        validation_alias = getattr(field_info, "validation_alias", None)
        choices: tuple[t.JsonValue, ...] | None = getattr(
            validation_alias,
            "choices",
            None,
        )
        if isinstance(choices, tuple):
            for choice in choices:
                if not isinstance(choice, str):
                    continue
                candidate = f"--{choice.replace('_', '-')}"
                if candidate != option_name and candidate not in extra_option_names:
                    extra_option_names.append(candidate)
        return extra_option_names

    @staticmethod
    def _custom_option_declarations(field_info: t.FieldInfo) -> list[str] | None:
        """Read explicit Typer declarations without interpreting their order.

        Returns:
            The custom declarations, or None when none are declared.

        """
        extra = getattr(field_info, "json_schema_extra", None)
        if isinstance(extra, Mapping):
            extra_map = cast("Mapping[str, Sequence[object]]", extra)
            declared = extra_map.get("typer_param_decls")
            if isinstance(declared, Sequence) and not isinstance(declared, str):
                return [str(item) for item in declared]
        return None

    @classmethod
    def _build_model_parameter(
        cls,
        field_name: str,
        field_info: t.FieldInfo,
        settings: t.Cli.ModelLike | None,
    ) -> Parameter:
        """Build a keyword-only Typer option from its public specification.

        Returns:
            The option parameter carrying its runtime annotation.

        """
        spec, annotation = cls.model_option_spec(field_name, field_info, settings)
        field_annotation = u.Cli.field_annotation(field_name, field_info)
        json_annotation = (
            field_info.rebuild_annotation()
            if u.Cli.json_option(field_annotation)
            else None
        )
        carrier, metavar = u.Cli.option_carrier(annotation)
        return u.Cli.framework_build_parameter(
            field_name,
            carrier,
            spec,
            json_annotation=json_annotation,
            metavar=metavar,
        )


__all__: list[str] = ["FlextCliCliModelOptions"]
