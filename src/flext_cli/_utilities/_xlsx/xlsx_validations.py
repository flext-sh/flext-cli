"""Apply typed data-validation plans through openpyxl.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from openpyxl.worksheet.datavalidation import DataValidation

import flext_cli
from flext_cli import p, t
from flext_cli._utilities import _xlsx
from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxAddresses

if TYPE_CHECKING:
    from openpyxl.worksheet.worksheet import Worksheet


class FlextCliUtilitiesXlsxValidations(FlextCliUtilitiesXlsxAddresses):
    """Translate validation variants and positive UI behavior at runtime."""

    # NOTE (multi-agent, mro-j2yt.1): showDropDown is the only inverted
    # external flag; caller models consistently express show_dropdown.
    @staticmethod
    def _comparison_operator(mode: str) -> t.Cli.XlsxComparisonOperator:
        operator: t.Cli.XlsxComparisonOperator
        match mode:
            case "between" | "equal":
                operator = mode
            case "not_between":
                operator = "notBetween"
            case "not_equal":
                operator = "notEqual"
            case "less_than":
                operator = "lessThan"
            case "less_or_equal":
                operator = "lessThanOrEqual"
            case "greater_than":
                operator = "greaterThan"
            case "greater_or_equal":
                operator = "greaterThanOrEqual"
            case _:
                msg = f"Unsupported comparison operator: {mode}"
                raise ValueError(msg)
        return operator

    @staticmethod
    def _validation_type(kind: str) -> t.Cli.XlsxValidationType:
        match kind:
            case "custom" | "date" | "decimal" | "list" | "time" | "whole":
                return kind
            case "text_length":
                return "textLength"
            case _:
                msg = f"Unsupported validation type: {kind}"
                raise ValueError(msg)

    @staticmethod
    def _inline_formula(values: tuple[str, ...]) -> str:
        if any("," in value or "\n" in value or "\r" in value for value in values):
            msg = "Inline validation values cannot contain commas or newlines"
            raise ValueError(msg)
        escaped = tuple(value.replace('"', '""') for value in values)
        formula = f'"{",".join(escaped)}"'
        if len(formula) > flext_cli.c.Cli.XLSX_INLINE_VALIDATION_FORMULA_LIMIT:
            msg = "Inline validation formula exceeds 255 characters"
            raise ValueError(msg)
        return formula

    @classmethod
    def _data_validation(cls, plan: p.Cli.XlsxDataValidationPlan) -> DataValidation:
        messages = plan.messages
        formula1: str | None = None
        formula2: str | None = None
        operator: t.Cli.XlsxComparisonOperator | None = None
        if plan.kind == "list":
            formula1 = (
                cls._inline_formula(plan.source.values)
                if plan.source.kind == "values"
                else _xlsx.FlextCliUtilitiesXlsxFormulaCodec.storage_formula(
                    plan.source.expression,
                )
            )
        elif plan.kind == "custom":
            formula1 = _xlsx.FlextCliUtilitiesXlsxFormulaCodec.storage_formula(
                plan.expression,
            )
        else:
            comparison = plan.comparison
            operator = cls._comparison_operator(comparison.mode)
            if isinstance(comparison, flext_cli.m.Cli.XlsxRangeComparison):
                formula1 = _xlsx.FlextCliUtilitiesXlsxFormulaCodec.storage_formula(
                    comparison.minimum,
                )
                formula2 = _xlsx.FlextCliUtilitiesXlsxFormulaCodec.storage_formula(
                    comparison.maximum,
                )
            elif isinstance(comparison, flext_cli.m.Cli.XlsxUnaryComparison):
                formula1 = _xlsx.FlextCliUtilitiesXlsxFormulaCodec.storage_formula(
                    comparison.expression,
                )
        return DataValidation(
            type=cls._validation_type(plan.kind),
            formula1=formula1,
            formula2=formula2,
            operator=operator,
            allowBlank=messages.allow_blank,
            showDropDown=not messages.show_dropdown,
            showInputMessage=messages.show_input,
            promptTitle=messages.input_title,
            prompt=messages.input_message,
            showErrorMessage=messages.show_error,
            errorStyle=messages.error_style,
            errorTitle=messages.error_title,
            error=messages.error_message,
        )

    @classmethod
    def _apply_validations(
        cls,
        worksheet: Worksheet,
        plans: tuple[p.Cli.XlsxDataValidationPlan, ...],
    ) -> p.Result[bool]:
        try:
            for plan in plans:
                validation = cls._data_validation(plan)
                worksheet.add_data_validation(validation)
                cast("p.Cli.XlsxDataValidationSurface", validation).add(
                    cls._range_ref(plan.area),
                )
        except (TypeError, ValueError) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return flext_cli.r[bool].fail(
                f"{flext_cli.c.Cli.XlsxError.RENDER_FAILED}: {detail}"
            )
        return flext_cli.r[bool].ok(value=True)


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxValidations",)
