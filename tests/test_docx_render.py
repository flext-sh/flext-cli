"""Model-driven DOCX rendering and reading contract tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from inspect import getfile
from io import BytesIO
from traceback import extract_tb
from typing import cast
from zipfile import BadZipFile, ZipFile

import flext_infra
import pytest
from docx import Document

import tests
from tests import m, p


class TestsFlextCliDocxRender:
    """Behavioral contract validated by this module."""

    @staticmethod
    def test_docx_template_failure_preserves_native_cause() -> None:
        """Invalid template packages retain their native failure and traceback."""
        template = BytesIO()
        with ZipFile(template, "w") as archive:
            archive.writestr("document.txt", "Template without OPC metadata")
        result = tests.u.Cli.docx_render(
            m.Cli.DocxRenderRequest(
                plan=m.Cli.DocxDocumentPlan(),
                template=template.getvalue(),
            ),
        )
        tests.tm.that(
            tests.tm.fail(result), has=str(tests.c.Cli.DocxError.DOCUMENT_LOAD_FAILED)
        )
        exception = tests.tm.instance(result.exception, KeyError)
        tests.tm.that(exception.__traceback__, none=False)
        tests.tm.that(
            extract_tb(exception.__traceback__)[-1].filename, eq=getfile(ZipFile)
        )
        with flext_infra.FlextInfraTestRunner.nodes.raises(KeyError) as raised:
            _ = result.value
        tests.tm.ok(raised.value is exception)

    @staticmethod
    def test_docx_render_is_reproducible_for_explicit_source_date_epoch() -> None:
        """Test docx render is reproducible for explicit source date epoch."""
        plan = m.Cli.DocxDocumentPlan(
            paragraphs=(
                m.Cli.DocxParagraphPlan(runs=(m.Cli.DocxRunPlan(text="Stable"),)),
            ),
        )
        request = m.Cli.DocxRenderRequest(plan=plan, source_date_epoch=0)

        first = tests.u.Cli.docx_render(request)
        second = tests.u.Cli.docx_render(request)

        tests.tm.that(first.success, eq=True, msg=first.error)
        tests.tm.that(second.success, eq=True, msg=second.error)
        tests.tm.that(first.value.content, eq=second.value.content)

    @staticmethod
    def test_docx_render_empty_document() -> None:
        """Rendering an empty plan produces a valid DOCX."""
        plan = m.Cli.DocxDocumentPlan()
        result = tests.u.Cli.docx_render(m.Cli.DocxRenderRequest(plan=plan))
        tests.tm.that(result.success, eq=True, msg=result.error)
        tests.tm.that(result.value.content[:2], eq=b"PK")
        document = Document(BytesIO(result.value.content))
        tests.tm.that(len(document.paragraphs), eq=0)

    @staticmethod
    def test_docx_render_paragraphs() -> None:
        """Rendered paragraphs contain the supplied text."""
        plan = m.Cli.DocxDocumentPlan(
            paragraphs=(
                m.Cli.DocxParagraphPlan(runs=(m.Cli.DocxRunPlan(text="Hello"),)),
                m.Cli.DocxParagraphPlan(runs=(m.Cli.DocxRunPlan(text="World"),)),
            ),
        )
        result = tests.u.Cli.docx_render(m.Cli.DocxRenderRequest(plan=plan))
        tests.tm.that(result.success, eq=True, msg=result.error)
        document = Document(BytesIO(result.value.content))
        tests.tm.that(
            [paragraph.text for paragraph in document.paragraphs], eq=["Hello", "World"]
        )

    @staticmethod
    def test_docx_render_with_styles() -> None:
        """Style attributes are preserved in the rendered document."""
        plan = m.Cli.DocxDocumentPlan(
            paragraphs=(
                m.Cli.DocxParagraphPlan(
                    runs=(
                        m.Cli.DocxRunPlan(
                            text="Styled",
                            style=m.Cli.DocxRunStyleSpec(
                                font=m.Cli.DocxFontSpec(
                                    bold=True,
                                    italic=True,
                                    color=m.Cli.DocxRgbColor(value="FF0000"),
                                ),
                            ),
                        ),
                    ),
                    alignment="center",
                ),
            ),
        )
        result = tests.u.Cli.docx_render(m.Cli.DocxRenderRequest(plan=plan))
        tests.tm.that(result.success, eq=True, msg=result.error)
        document = Document(BytesIO(result.value.content))
        paragraph = document.paragraphs[0]
        tests.tm.that(paragraph.alignment, eq=1)  # WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.runs[0]
        tests.tm.that(run.font.bold, eq=True)
        tests.tm.that(run.font.italic, eq=True)
        tests.tm.that(str(run.font.color.rgb), eq="FF0000")

    @staticmethod
    @pytest.mark.parametrize("state", [True, False, None])
    def test_docx_nullable_formatting_matches_real_consumer(
        *, state: bool | None
    ) -> None:
        """Render the eight tri-state properties through real python-docx objects."""
        font_spec = m.Cli.DocxFontSpec(
            superscript=state,
            all_caps=state,
            small_caps=state,
        )
        subscript_spec = m.Cli.DocxFontSpec(subscript=state)
        pagination_spec = m.Cli.DocxParagraphFormatSpec(
            keep_together=state,
            keep_with_next=state,
            page_break_before=state,
            widow_control=state,
        )
        plan = m.Cli.DocxDocumentPlan(
            paragraphs=(
                m.Cli.DocxParagraphPlan(
                    runs=(
                        m.Cli.DocxRunPlan(
                            text="Variants",
                            style=m.Cli.DocxRunStyleSpec(font=font_spec),
                        ),
                    ),
                    style_spec=m.Cli.DocxParagraphStyleSpec(
                        paragraph_format=pagination_spec,
                    ),
                ),
                m.Cli.DocxParagraphPlan(
                    runs=(
                        m.Cli.DocxRunPlan(
                            text="Subscript",
                            style=m.Cli.DocxRunStyleSpec(font=subscript_spec),
                        ),
                    ),
                ),
            ),
        )
        result = tests.tm.ok(
            tests.u.Cli.docx_render(m.Cli.DocxRenderRequest(plan=plan, template=None))
        )
        document = Document(BytesIO(result.content))
        font = document.paragraphs[0].runs[0].font
        subscript = document.paragraphs[1].runs[0].font
        pagination = document.paragraphs[0].paragraph_format

        expected = Document()
        paragraph = expected.add_paragraph()
        expected_font = paragraph.add_run().font
        expected_subscript = expected.add_paragraph().add_run().font
        expected_pagination = paragraph.paragraph_format
        expected_font.superscript = font_spec.superscript
        expected_font.all_caps = font_spec.all_caps
        expected_font.small_caps = font_spec.small_caps
        expected_subscript.subscript = subscript_spec.subscript
        expected_pagination.keep_together = pagination_spec.keep_together
        expected_pagination.keep_with_next = pagination_spec.keep_with_next
        expected_pagination.page_break_before = pagination_spec.page_break_before
        expected_pagination.widow_control = pagination_spec.widow_control

        tests.tm.that(font.superscript, eq=expected_font.superscript)
        tests.tm.that(font.all_caps, eq=expected_font.all_caps)
        tests.tm.that(font.small_caps, eq=expected_font.small_caps)
        tests.tm.that(subscript.subscript, eq=expected_subscript.subscript)
        assert_pagination_flags_match(
            cast("p.Cli.DocxParagraphFormatSurface", pagination),
            cast("p.Cli.DocxParagraphFormatSurface", expected_pagination),
        )

    @staticmethod
    def test_docx_render_with_table() -> None:
        """Tables are rendered with the expected cell content."""
        plan = m.Cli.DocxDocumentPlan(
            tables=(
                m.Cli.DocxTablePlan(
                    rows=tuple(
                        m.Cli.DocxTableRowPlan(
                            cells=tuple(
                                m.Cli.DocxTableCellPlan(
                                    paragraphs=(
                                        m.Cli.DocxParagraphPlan(
                                            runs=(m.Cli.DocxRunPlan(text=text),),
                                        ),
                                    ),
                                )
                                for text in row
                            ),
                        )
                        for row in (("A", "B"), ("C", "D"))
                    ),
                ),
            ),
        )
        result = tests.u.Cli.docx_render(m.Cli.DocxRenderRequest(plan=plan))
        tests.tm.that(result.success, eq=True, msg=result.error)
        document = Document(BytesIO(result.value.content))
        tests.tm.that(len(document.tables), eq=1)
        table = document.tables[0]
        tests.tm.that(table.rows[0].cells[0].text, eq="A")
        tests.tm.that(table.rows[0].cells[1].text, eq="B")
        tests.tm.that(table.rows[1].cells[0].text, eq="C")
        tests.tm.that(table.rows[1].cells[1].text, eq="D")

    @staticmethod
    def test_docx_render_core_properties() -> None:
        """Core document properties are embedded in the rendered bytes."""
        plan = m.Cli.DocxDocumentPlan(
            paragraphs=(
                m.Cli.DocxParagraphPlan(runs=(m.Cli.DocxRunPlan(text="Doc"),)),
            ),
            core_properties={"title": "Test Title", "author": "Test Author"},
        )
        result = tests.u.Cli.docx_render(m.Cli.DocxRenderRequest(plan=plan))
        tests.tm.that(result.success, eq=True, msg=result.error)
        document = Document(BytesIO(result.value.content))
        tests.tm.that(document.core_properties.title, eq="Test Title")
        tests.tm.that(document.core_properties.author, eq="Test Author")

    @staticmethod
    def test_docx_render_accounting_underline() -> None:
        """Accounting underline values are serialized and read back."""
        plan = m.Cli.DocxDocumentPlan(
            paragraphs=(
                m.Cli.DocxParagraphPlan(
                    runs=(
                        m.Cli.DocxRunPlan(
                            text="Underlined",
                            style=m.Cli.DocxRunStyleSpec(
                                font=m.Cli.DocxFontSpec(underline="singleAccounting"),
                            ),
                        ),
                    ),
                ),
            ),
        )
        result = tests.u.Cli.docx_render(m.Cli.DocxRenderRequest(plan=plan))
        tests.tm.that(result.success, eq=True, msg=result.error)
        read_result = tests.u.Cli.docx_read(result.value.content)
        tests.tm.that(read_result.success, eq=True, msg=read_result.error)
        font = read_result.value.paragraphs[0].runs[0].style.font
        tests.tm.that(font, ne=None)
        if font is not None:
            tests.tm.that(font.underline, eq="singleAccounting")

    @staticmethod
    def test_docx_read_round_trip() -> None:
        """Reading rendered bytes reproduces the document plan."""
        plan = m.Cli.DocxDocumentPlan(
            paragraphs=(
                m.Cli.DocxParagraphPlan(runs=(m.Cli.DocxRunPlan(text="Hello"),)),
                m.Cli.DocxParagraphPlan(
                    runs=(m.Cli.DocxRunPlan(text="World"),),
                    alignment="right",
                ),
            ),
        )
        render_result = tests.u.Cli.docx_render(m.Cli.DocxRenderRequest(plan=plan))
        tests.tm.that(render_result.success, eq=True, msg=render_result.error)
        read_result = tests.u.Cli.docx_read(render_result.value.content)
        tests.tm.that(read_result.success, eq=True, msg=read_result.error)
        tests.tm.that(read_result.value.paragraphs[0].runs[0].text, eq="Hello")
        tests.tm.that(read_result.value.paragraphs[1].runs[0].text, eq="World")
        tests.tm.that(read_result.value.paragraphs[1].alignment, eq="right")

    @staticmethod
    def test_docx_read_rejects_invalid_bytes() -> None:
        """Reading invalid bytes returns a failure result."""
        result = tests.u.Cli.docx_read(b"not a docx")
        tests.u.Tests.assert_document_failure(
            result,
            BadZipFile,
            error_code=str(tests.c.Cli.DocxError.DOCUMENT_LOAD_FAILED),
        )

    @staticmethod
    def test_docx_snapshot_failure_preserves_native_cause() -> None:
        """A loaded document retains a native error found while reading its runs."""
        plan = m.Cli.DocxDocumentPlan(
            paragraphs=(
                m.Cli.DocxParagraphPlan(
                    runs=(
                        m.Cli.DocxRunPlan(
                            text="Bad font",
                            style=m.Cli.DocxRunStyleSpec(
                                font=m.Cli.DocxFontSpec(size=12.0),
                            ),
                        ),
                    ),
                ),
            ),
        )
        document = tests.tm.ok(
            tests.u.Cli.docx_render(m.Cli.DocxRenderRequest(plan=plan))
        )
        malformed = BytesIO()
        with (
            ZipFile(BytesIO(document.content)) as original,
            ZipFile(malformed, "w") as archive,
        ):
            for member in original.infolist():
                content = original.read(member)
                if member.filename == "word/document.xml":
                    marker = b'<w:sz w:val="24"/>'
                    tests.tm.that(content.count(marker), eq=1)
                    content = content.replace(marker, b'<w:sz w:val="bad"/>')
                archive.writestr(member, content)

        result = tests.u.Cli.docx_read(malformed.getvalue())

        tests.u.Tests.assert_document_failure(
            result, ValueError, error_code=str(tests.c.Cli.DocxError.RENDER_FAILED)
        )

    @staticmethod
    def test_docx_missing_style_preserves_native_cause() -> None:
        """A typed plan retains the native lookup failure for a missing style."""
        plan = m.Cli.DocxDocumentPlan(
            paragraphs=(m.Cli.DocxParagraphPlan(style="Missing paragraph style"),),
        )

        result = tests.u.Cli.docx_render(m.Cli.DocxRenderRequest(plan=plan))

        tests.u.Tests.assert_document_failure(
            result, KeyError, error_code=str(tests.c.Cli.DocxError.RENDER_FAILED)
        )


def assert_pagination_flags_match(
    pagination: p.Cli.DocxParagraphFormatSurface,
    expected_pagination: p.Cli.DocxParagraphFormatSurface,
) -> None:
    """Assert the four paragraph pagination flags match one expected set."""
    tests.tm.that(pagination.keep_together, eq=expected_pagination.keep_together)
    tests.tm.that(pagination.keep_with_next, eq=expected_pagination.keep_with_next)
    tests.tm.that(
        pagination.page_break_before, eq=expected_pagination.page_break_before
    )
    tests.tm.that(pagination.widow_control, eq=expected_pagination.widow_control)
