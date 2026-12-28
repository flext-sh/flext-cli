# AUTO-GENERATED FILE — Regenerate with: make check
"""Lightweight public utility boundary for generic XLSX bytes.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from flext_cli import p


class _FlextCliUtilitiesXlsxAddresses:
    """Calls to ``FlextCliUtilitiesXlsxAddresses``."""

    @staticmethod
    def xlsx_format_reference(
        request: p.Cli.XlsxFormatReferenceRequest,
    ) -> p.Result[p.Cli.XlsxReference]:
        """Format one validated range as a canonical Excel reference.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxAddresses

        part = FlextCliUtilitiesXlsxAddresses
        return part.xlsx_format_reference(request)

    @staticmethod
    def xlsx_parse_range(
        request: p.Cli.XlsxParseRangeRequest,
    ) -> p.Result[p.Cli.XlsxCellRange]:
        """Parse one concrete A1 cell/range through the XLSX adapter.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxAddresses

        part = FlextCliUtilitiesXlsxAddresses
        return part.xlsx_parse_range(request)


class _FlextCliUtilitiesXlsxArchive:
    """Calls to ``FlextCliUtilitiesXlsxArchive``."""

    @staticmethod
    def xlsx_inspect(
        request: p.Cli.XlsxArchiveInspectionRequest,
    ) -> p.Result[p.Cli.XlsxArchiveInspection]:
        """Inspect workbook bytes without extracting or trusting package XML.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxArchive

        part = FlextCliUtilitiesXlsxArchive
        return part.xlsx_inspect(request)


class _FlextCliUtilitiesXlsxCatalog:
    """Calls to ``FlextCliUtilitiesXlsxCatalog``."""

    @staticmethod
    def xlsx_style_catalog(
        request: p.Cli.XlsxStyleCatalogRequest,
    ) -> p.Result[p.Cli.XlsxStyleCatalog]:
        """Extract all cell-used visual styles and deduplicate them.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxCatalog

        part = FlextCliUtilitiesXlsxCatalog
        return part.xlsx_style_catalog(request)

    @staticmethod
    def xlsx_style_template(
        request: p.Cli.XlsxStyleTemplateRequest,
    ) -> p.Result[p.Cli.XlsxStyleTemplateResult]:
        """Emit a blank workbook containing only deduplicated visual styles.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxCatalog

        part = FlextCliUtilitiesXlsxCatalog
        return part.xlsx_style_template(request)


class _FlextCliUtilitiesXlsxDefinedNameValues:
    """Calls to ``FlextCliUtilitiesXlsxDefinedNameValues``."""

    @staticmethod
    def xlsx_defined_name_values(
        request: p.Cli.XlsxDefinedNameValuesRequest,
    ) -> p.Result[p.Cli.XlsxDefinedNameValuesResult]:
        """Read cached values for a defined name from data-only workbook bytes.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxDefinedNameValues

        part = FlextCliUtilitiesXlsxDefinedNameValues
        return part.xlsx_defined_name_values(request)


class _FlextCliUtilitiesXlsxFormulaCodec:
    """Calls to ``FlextCliUtilitiesXlsxFormulaCodec``."""

    @staticmethod
    def storage_formula(formula: str) -> str:
        """Prefix every future function call outside string literals.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxFormulaCodec

        part = FlextCliUtilitiesXlsxFormulaCodec
        return part.storage_formula(formula)


class _FlextCliUtilitiesXlsxRecalc:
    """Calls to ``FlextCliUtilitiesXlsxRecalc``."""

    @staticmethod
    def xlsx_recalc(
        request: p.Cli.XlsxRecalcRequest,
    ) -> p.Result[p.Cli.XlsxRecalcResult]:
        """Recalculate every formula cache through the headless office engine.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxRecalc

        part = FlextCliUtilitiesXlsxRecalc
        return part.xlsx_recalc(request)

    @staticmethod
    def xlsx_recalc_parity(
        request: p.Cli.XlsxRecalcParityRequest,
    ) -> p.Result[p.Cli.XlsxRecalcParityReport]:
        """Recalculate and compare cached values against source formulas.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxRecalc

        part = FlextCliUtilitiesXlsxRecalc
        return part.xlsx_recalc_parity(request)


class _FlextCliUtilitiesXlsxRenderer:
    """Calls to ``FlextCliUtilitiesXlsxRenderer``."""

    @staticmethod
    def xlsx_render(
        request: p.Cli.XlsxRenderRequest,
    ) -> p.Result[p.Cli.XlsxRenderResult]:
        """Render typed sheets, names, styles, and rules into workbook bytes.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxRenderer

        part = FlextCliUtilitiesXlsxRenderer
        return part.xlsx_render(request)


class _FlextCliUtilitiesXlsxSnapshot:
    """Calls to ``FlextCliUtilitiesXlsxSnapshot``."""

    @staticmethod
    def xlsx_snapshot(
        request: p.Cli.XlsxSnapshotRequest,
    ) -> p.Result[p.Cli.XlsxWorkbookSnapshot]:
        """Inspect workbook bytes into one immutable semantic snapshot.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxSnapshot

        part = FlextCliUtilitiesXlsxSnapshot
        return part.xlsx_snapshot(request)


class FlextCliUtilitiesXlsx(
    _FlextCliUtilitiesXlsxAddresses,
    _FlextCliUtilitiesXlsxArchive,
    _FlextCliUtilitiesXlsxCatalog,
    _FlextCliUtilitiesXlsxDefinedNameValues,
    _FlextCliUtilitiesXlsxFormulaCodec,
    _FlextCliUtilitiesXlsxRecalc,
    _FlextCliUtilitiesXlsxRenderer,
    _FlextCliUtilitiesXlsxSnapshot,
):
    """Compose the workbook operations through their shared XLSX bases."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsx",)
