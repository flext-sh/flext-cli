# AUTO-GENERATED FILE — Regenerate with: make check
"""Lightweight public utility boundary for DOCX and PPTX bytes.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from flext_cli import p


class _FlextCliUtilitiesDocxReader:
    """Calls to ``FlextCliUtilitiesDocxReader``."""

    @staticmethod
    def docx_read(source: bytes) -> p.Result[p.Cli.DocxDocumentPlan]:
        """Read document bytes into a validated plan.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._documents import FlextCliUtilitiesDocxReader

        part = FlextCliUtilitiesDocxReader
        return part.docx_read(source)


class _FlextCliUtilitiesDocxRenderer:
    """Calls to ``FlextCliUtilitiesDocxRenderer``."""

    @staticmethod
    def docx_render(
        request: p.Cli.DocxRenderRequest,
    ) -> p.Result[p.Cli.DocxRenderResult]:
        """Render typed paragraphs, tables, and sections into document bytes.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._documents import FlextCliUtilitiesDocxRenderer

        part = FlextCliUtilitiesDocxRenderer
        return part.docx_render(request)


class _FlextCliUtilitiesPptxReader:
    """Calls to ``FlextCliUtilitiesPptxReader``."""

    @staticmethod
    def read_presentation(source: bytes) -> p.Result[p.Cli.PptxPresentationPlan]:
        """Read presentation bytes into a validated plan.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._documents import FlextCliUtilitiesPptxReader

        part = FlextCliUtilitiesPptxReader
        return part.read_presentation(source)


class _FlextCliUtilitiesPptxRenderer:
    """Calls to ``FlextCliUtilitiesPptxRenderer``."""

    @staticmethod
    def render_presentation(
        request: p.Cli.PptxRenderRequest,
    ) -> p.Result[p.Cli.PptxRenderResult]:
        """Render typed slides into presentation bytes.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._documents import FlextCliUtilitiesPptxRenderer

        part = FlextCliUtilitiesPptxRenderer
        return part.render_presentation(request)


class FlextCliUtilitiesDocuments(
    _FlextCliUtilitiesDocxReader,
    _FlextCliUtilitiesDocxRenderer,
    _FlextCliUtilitiesPptxReader,
    _FlextCliUtilitiesPptxRenderer,
):
    """Load python-docx and python-pptx only when a document operation runs."""


__all__: list[str] = ["FlextCliUtilitiesDocuments"]
