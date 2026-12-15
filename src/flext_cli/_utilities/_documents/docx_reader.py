"""Generic model-driven DOCX reader.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping
from io import BytesIO
from types import MappingProxyType
from typing import TYPE_CHECKING, Literal, cast
from zipfile import BadZipFile

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_UNDERLINE
from flext_core import r

import flext_cli
from flext_cli import p, t

if TYPE_CHECKING:
    from docx.table import Table


if TYPE_CHECKING:
    from docx.document import Document as DocumentType
    from docx.text.paragraph import Paragraph
    from docx.text.run import Run


type _DOCX_UNDERLINE_VALUE = Literal[
    "single",
    "double",
    "singleAccounting",
    "doubleAccounting",
]


class FlextCliUtilitiesDocxReader:
    """Read DOCX bytes into an immutable document plan."""

    # NOTE (multi-agent, mro-j2yt.1): python-docx objects stay inside this
    # module; consumers receive only validated plans.

    @classmethod
    def docx_read(cls, source: bytes) -> p.Result[p.Cli.DocxDocumentPlan]:
        """Read document bytes into a validated plan.

        Returns:
            The resulting ``p.Result[p.Cli.DocxDocumentPlan]``.

        """
        try:
            document = Document(BytesIO(source))
        except (OSError, ValueError, KeyError, BadZipFile) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return r[p.Cli.DocxDocumentPlan].fail(
                f"{flext_cli.c.Cli.DocxError.DOCUMENT_LOAD_FAILED}: {detail}",
                exception=exc,
            )
        try:
            plan = cls._snapshot_document(document)
        except (TypeError, ValueError) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return r[p.Cli.DocxDocumentPlan].fail(
                f"{flext_cli.c.Cli.DocxError.RENDER_FAILED}: {detail}",
                exception=exc,
            )
        return r[p.Cli.DocxDocumentPlan].ok(plan)

    @classmethod
    def _snapshot_document(
        cls, document: DocumentType
    ) -> flext_cli.m.Cli.DocxDocumentPlan:
        paragraphs = tuple(
            flext_cli.m.Cli.DocxParagraphPlan.model_validate(
                cls._snapshot_paragraph(paragraph), from_attributes=True
            )
            for paragraph in document.paragraphs
        )
        tables = tuple(
            flext_cli.m.Cli.DocxTablePlan.model_validate(
                cls._snapshot_table(table), from_attributes=True
            )
            for table in document.tables
        )
        return flext_cli.m.Cli.DocxDocumentPlan(
            paragraphs=paragraphs,
            tables=tables,
            sections=(),
            core_properties=cls._snapshot_core_properties(document),
        )

    @classmethod
    def _snapshot_paragraph(cls, paragraph: Paragraph) -> p.Cli.DocxParagraphPlan:
        runs = tuple(
            flext_cli.m.Cli.DocxRunPlan.model_validate(
                cls._snapshot_run(run), from_attributes=True
            )
            for run in paragraph.runs
        )
        alignment = cls._snapshot_alignment(
            cast(
                "p.Cli.DocxParagraphFormatSurface",
                paragraph.paragraph_format,
            ).alignment,
        )
        return flext_cli.m.Cli.DocxParagraphPlan(
            runs=runs,
            style=paragraph.style.name if paragraph.style else None,
            alignment=alignment,
        )

    @classmethod
    def _snapshot_run(cls, run: Run) -> flext_cli.m.Cli.DocxRunPlan:
        font = run.font
        color = None
        if font.color and font.color.rgb:
            color = flext_cli.m.Cli.DocxRgbColor(value=str(font.color.rgb))
        style = flext_cli.m.Cli.DocxRunStyleSpec(
            font=flext_cli.m.Cli.DocxFontSpec(
                name=font.name,
                size=font.size.pt if font.size else None,
                bold=font.bold,
                italic=font.italic,
                underline=cls._snapshot_underline(underline=font.underline),
                strike=font.strike,
                color=color,
            ),
        )
        return flext_cli.m.Cli.DocxRunPlan(text=run.text, style=style)

    @classmethod
    def _snapshot_table(cls, table: Table) -> p.Cli.DocxTablePlan:
        rows = tuple(
            flext_cli.m.Cli.DocxTableRowPlan(
                cells=tuple(
                    flext_cli.m.Cli.DocxTableCellPlan(
                        paragraphs=tuple(
                            flext_cli.m.Cli.DocxParagraphPlan.model_validate(
                                cls._snapshot_paragraph(paragraph),
                                from_attributes=True,
                            )
                            for paragraph in cell.paragraphs
                        ),
                    )
                    for cell in row.cells
                ),
            )
            for row in table.rows
        )
        return flext_cli.m.Cli.DocxTablePlan(rows=rows)

    @classmethod
    def _snapshot_core_properties(cls, document: DocumentType) -> t.JsonMapping:
        core_props = document.core_properties
        properties: t.MutableStrMapping = {}
        for key in ("author", "title", "subject", "keywords", "comments", "category"):
            value = getattr(core_props, key, None)
            if value:
                properties[key] = str(value)
        return MappingProxyType(properties)

    @staticmethod
    def _snapshot_alignment(alignment: WD_ALIGN_PARAGRAPH | None) -> str | None:
        if alignment is None:
            return None
        mapping: Mapping[WD_ALIGN_PARAGRAPH, str] = {
            WD_ALIGN_PARAGRAPH.LEFT: "left",
            WD_ALIGN_PARAGRAPH.CENTER: "center",
            WD_ALIGN_PARAGRAPH.RIGHT: "right",
            WD_ALIGN_PARAGRAPH.JUSTIFY: "justify",
            WD_ALIGN_PARAGRAPH.DISTRIBUTE: "distribute",
        }
        return mapping.get(alignment)

    @staticmethod
    def _snapshot_underline(
        *,
        underline: WD_UNDERLINE | int | bool | None,
    ) -> _DOCX_UNDERLINE_VALUE | None:
        if underline is None or underline is False:
            return None
        mapping: Mapping[WD_UNDERLINE | int, _DOCX_UNDERLINE_VALUE] = {
            WD_UNDERLINE.SINGLE: "single",
            WD_UNDERLINE.DOUBLE: "double",
            9: "singleAccounting",
            11: "doubleAccounting",
        }
        return mapping.get(underline)


__all__: tuple[str, ...] = ("FlextCliUtilitiesDocxReader",)
