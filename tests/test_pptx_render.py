"""Model-driven PPTX rendering and reading contract tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from io import BytesIO
from zipfile import BadZipFile, ZipFile

import flext_infra

import tests


class TestsFlextCliPptxRender:
    """Behavioral contract validated by this module."""

    @staticmethod
    def test_pptx_template_failure_preserves_native_cause() -> None:
        """Invalid template packages retain their native failure and traceback."""
        template = BytesIO()
        with ZipFile(template, "w") as archive:
            archive.writestr("presentation.txt", "Template without OPC metadata")
        result = tests.u.Cli.render_presentation(
            tests.m.Cli.PptxRenderRequest(
                plan=tests.m.Cli.PptxPresentationPlan(),
                template=template.getvalue(),
            ),
        )
        tests.tm.that(
            tests.tm.fail(result),
            has=str(tests.c.Cli.PptxError.PRESENTATION_LOAD_FAILED),
        )
        exception = tests.tm.instance(result.exception, KeyError)
        tests.tm.that(exception.__traceback__, none=False)
        with flext_infra.FlextInfraTestRunner.nodes.raises(KeyError) as raised:
            _ = result.value
        tests.tm.ok(raised.value is exception)

    @staticmethod
    def test_pptx_render_empty_presentation() -> None:
        """Rendering an empty plan produces a valid PPTX."""
        plan = tests.m.Cli.PptxPresentationPlan()
        rendered = tests.tm.ok(
            tests.u.Cli.render_presentation(tests.m.Cli.PptxRenderRequest(plan=plan))
        )
        tests.tm.that(rendered.content[:2], eq=b"PK")
        restored = tests.tm.ok(tests.u.Cli.read_presentation(rendered.content))
        tests.tm.that(len(restored.slides), eq=0)

    @staticmethod
    def test_pptx_render_with_slides() -> None:
        """Rendered slides contain the supplied titles."""
        plan = tests.m.Cli.PptxPresentationPlan(
            slides=(
                tests.m.Cli.PptxSlidePlan(title="Hello"),
                tests.m.Cli.PptxSlidePlan(title="World"),
            ),
        )
        rendered = tests.tm.ok(
            tests.u.Cli.render_presentation(tests.m.Cli.PptxRenderRequest(plan=plan))
        )
        restored = tests.tm.ok(tests.u.Cli.read_presentation(rendered.content))
        tests.tm.that(
            tuple(slide.title for slide in restored.slides), eq=("Hello", "World")
        )

    @staticmethod
    def test_pptx_render_core_properties() -> None:
        """Core presentation properties are embedded in the rendered bytes."""
        plan = tests.m.Cli.PptxPresentationPlan(
            slides=(tests.m.Cli.PptxSlidePlan(title="Slide"),),
            core_properties={"title": "Test Title", "author": "Test Author"},
        )
        rendered = tests.tm.ok(
            tests.u.Cli.render_presentation(tests.m.Cli.PptxRenderRequest(plan=plan))
        )
        restored = tests.tm.ok(tests.u.Cli.read_presentation(rendered.content))
        tests.tm.that(restored.core_properties["title"], eq="Test Title")
        tests.tm.that(restored.core_properties["author"], eq="Test Author")

    @staticmethod
    def test_pptx_read_round_trip() -> None:
        """Reading rendered bytes reproduces the presentation plan."""
        plan = tests.m.Cli.PptxPresentationPlan(
            slides=(
                tests.m.Cli.PptxSlidePlan(title="Hello"),
                tests.m.Cli.PptxSlidePlan(title="World"),
            ),
        )
        render_result = tests.u.Cli.render_presentation(
            tests.m.Cli.PptxRenderRequest(plan=plan)
        )
        tests.tm.that(render_result.success, eq=True, msg=render_result.error)
        read_result = tests.u.Cli.read_presentation(render_result.value.content)
        tests.tm.that(read_result.success, eq=True, msg=read_result.error)
        tests.tm.that(read_result.value.slides[0].title, eq="Hello")
        tests.tm.that(read_result.value.slides[1].title, eq="World")

    @staticmethod
    def test_pptx_read_rejects_invalid_bytes() -> None:
        """Reading invalid bytes returns a failure result."""
        result = tests.u.Cli.read_presentation(b"not a pptx")
        tests.u.Tests.assert_document_failure(
            result,
            BadZipFile,
            error_code=str(tests.c.Cli.PptxError.PRESENTATION_LOAD_FAILED),
        )

    @staticmethod
    def test_pptx_snapshot_failure_preserves_native_cause() -> None:
        """A loaded presentation retains the native failure in a placeholder."""
        plan = tests.m.Cli.PptxPresentationPlan(
            slides=(tests.m.Cli.PptxSlidePlan(title="Bad placeholder"),),
        )
        presentation = tests.tm.ok(
            tests.u.Cli.render_presentation(tests.m.Cli.PptxRenderRequest(plan=plan)),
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
                    tests.tm.that(content.count(marker), eq=1)
                    content = content.replace(
                        marker, b'<p:ph type="ctrTitle" idx="bad"/>'
                    )
                archive.writestr(member, content)

        result = tests.u.Cli.read_presentation(malformed.getvalue())

        tests.u.Tests.assert_document_failure(
            result, ValueError, error_code=str(tests.c.Cli.PptxError.RENDER_FAILED)
        )

    @staticmethod
    def test_pptx_invalid_revision_preserves_native_cause() -> None:
        """A typed plan retains the native core-property validation failure."""
        plan = tests.m.Cli.PptxPresentationPlan(core_properties={"revision": 0})

        result = tests.u.Cli.render_presentation(
            tests.m.Cli.PptxRenderRequest(plan=plan)
        )

        tests.u.Tests.assert_document_failure(
            result, ValueError, error_code=str(tests.c.Cli.PptxError.RENDER_FAILED)
        )


__all__: list[str] = ["TestsFlextCliPptxRender"]
