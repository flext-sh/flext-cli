"""Model-driven PPTX rendering and reading contract tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from io import BytesIO
from zipfile import BadZipFile, ZipFile

from tests import c, m, tm, u


class TestsFlextCliPptxRender:
    """Behavioral contract validated by this module."""

    @staticmethod
    def test_pptx_template_failure_preserves_native_cause() -> None:
        """Invalid template packages retain their native failure and traceback."""
        template = BytesIO()
        with ZipFile(template, "w") as archive:
            archive.writestr("presentation.txt", "Template without OPC metadata")
        result = u.Cli.render_presentation(
            m.Cli.PptxRenderRequest(
                plan=m.Cli.PptxPresentationPlan(),
                template=template.getvalue(),
            ),
        )
        tm.that(tm.fail(result), has=str(c.Cli.PptxError.PRESENTATION_LOAD_FAILED))
        exception = tm.instance(result.exception, KeyError)
        tm.that(exception.__traceback__, none=False)
        with u.Tests.raises(KeyError) as raised:
            _ = result.value
        tm.ok(raised.value is exception)

    @staticmethod
    def test_pptx_render_empty_presentation() -> None:
        """Rendering an empty plan produces a valid PPTX."""
        plan = m.Cli.PptxPresentationPlan()
        rendered = tm.ok(u.Cli.render_presentation(m.Cli.PptxRenderRequest(plan=plan)))
        tm.that(rendered.content[:2], eq=b"PK")
        restored = tm.ok(u.Cli.read_presentation(rendered.content))
        tm.that(len(restored.slides), eq=0)

    @staticmethod
    def test_pptx_render_with_slides() -> None:
        """Rendered slides contain the supplied titles."""
        plan = m.Cli.PptxPresentationPlan(
            slides=(
                m.Cli.PptxSlidePlan(title="Hello"),
                m.Cli.PptxSlidePlan(title="World"),
            ),
        )
        rendered = tm.ok(u.Cli.render_presentation(m.Cli.PptxRenderRequest(plan=plan)))
        restored = tm.ok(u.Cli.read_presentation(rendered.content))
        tm.that(tuple(slide.title for slide in restored.slides), eq=("Hello", "World"))

    @staticmethod
    def test_pptx_render_core_properties() -> None:
        """Core presentation properties are embedded in the rendered bytes."""
        plan = m.Cli.PptxPresentationPlan(
            slides=(m.Cli.PptxSlidePlan(title="Slide"),),
            core_properties={"title": "Test Title", "author": "Test Author"},
        )
        rendered = tm.ok(u.Cli.render_presentation(m.Cli.PptxRenderRequest(plan=plan)))
        restored = tm.ok(u.Cli.read_presentation(rendered.content))
        tm.that(restored.core_properties["title"], eq="Test Title")
        tm.that(restored.core_properties["author"], eq="Test Author")

    @staticmethod
    def test_pptx_read_round_trip() -> None:
        """Reading rendered bytes reproduces the presentation plan."""
        plan = m.Cli.PptxPresentationPlan(
            slides=(
                m.Cli.PptxSlidePlan(title="Hello"),
                m.Cli.PptxSlidePlan(title="World"),
            ),
        )
        render_result = u.Cli.render_presentation(m.Cli.PptxRenderRequest(plan=plan))
        tm.that(render_result.success, eq=True, msg=render_result.error)
        read_result = u.Cli.read_presentation(render_result.value.content)
        tm.that(read_result.success, eq=True, msg=read_result.error)
        tm.that(read_result.value.slides[0].title, eq="Hello")
        tm.that(read_result.value.slides[1].title, eq="World")

    @staticmethod
    def test_pptx_read_rejects_invalid_bytes() -> None:
        """Reading invalid bytes returns a failure result."""
        result = u.Cli.read_presentation(b"not a pptx")
        tm.fail(result.success)
        tm.that(result.error, has=str(c.Cli.PptxError.PRESENTATION_LOAD_FAILED))
        exception = tm.instance(result.exception, BadZipFile)
        tm.that(exception.__traceback__, none=False)
        with u.Tests.raises(BadZipFile) as raised:
            _ = result.value
        tm.ok(raised.value is exception)

    @staticmethod
    def test_pptx_snapshot_failure_preserves_native_cause() -> None:
        """A loaded presentation retains the native failure in a placeholder."""
        plan = m.Cli.PptxPresentationPlan(
            slides=(m.Cli.PptxSlidePlan(title="Bad placeholder"),),
        )
        presentation = tm.ok(
            u.Cli.render_presentation(m.Cli.PptxRenderRequest(plan=plan)),
        )
        malformed = BytesIO()
        with (
            ZipFile(BytesIO(presentation.content)) as original,
            ZipFile(malformed, "w") as archive,
        ):
            for member in original.infolist():
                content = original.read(member)
                if member.filename == "ppt/slides/slide1.xml":
                    marker = b'<p:ph type="ctrTitle"/>'
                    tm.that(content.count(marker), eq=1)
                    content = content.replace(
                        marker, b'<p:ph type="ctrTitle" idx="bad"/>'
                    )
                archive.writestr(member, content)

        result = u.Cli.read_presentation(malformed.getvalue())

        tm.that(tm.fail(result), has=str(c.Cli.PptxError.RENDER_FAILED))
        exception = tm.instance(result.exception, ValueError)
        tm.that(exception.__traceback__, none=False)
        with u.Tests.raises(ValueError) as raised:
            _ = result.value
        tm.ok(raised.value is exception)

    @staticmethod
    def test_pptx_invalid_revision_preserves_native_cause() -> None:
        """A typed plan retains the native core-property validation failure."""
        plan = m.Cli.PptxPresentationPlan(core_properties={"revision": 0})

        result = u.Cli.render_presentation(m.Cli.PptxRenderRequest(plan=plan))

        tm.that(tm.fail(result), has=str(c.Cli.PptxError.RENDER_FAILED))
        exception = tm.instance(result.exception, ValueError)
        tm.that(exception.__traceback__, none=False)
        with u.Tests.raises(ValueError) as raised:
            _ = result.value
        tm.ok(raised.value is exception)


__all__: list[str] = ["TestsFlextCliPptxRender"]
