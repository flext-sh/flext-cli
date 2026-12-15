"""Generic model-driven PPTX reader.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from io import BytesIO
from types import MappingProxyType
from typing import TYPE_CHECKING
from zipfile import BadZipFile

from flext_core import r
from pptx import Presentation
from pptx.exc import PackageNotFoundError

import flext_cli

if TYPE_CHECKING:
    from pptx.presentation import Presentation as PresentationType


class FlextCliUtilitiesPptxReader:
    """Read PPTX bytes into an immutable presentation plan."""

    # NOTE (multi-agent, mro-j2yt.1): python-pptx objects stay inside this
    # module; consumers receive only validated plans.

    @classmethod
    def read_presentation(
        cls, source: bytes
    ) -> flext_cli.p.Result[flext_cli.p.Cli.PptxPresentationPlan]:
        """Read presentation bytes into a validated plan.

        Returns:
            The resulting ``p.Result[p.Cli.PptxPresentationPlan]``.

        """
        try:
            presentation = Presentation(BytesIO(source))
        except (OSError, ValueError, KeyError, BadZipFile, PackageNotFoundError) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return r[flext_cli.p.Cli.PptxPresentationPlan].fail(
                f"{flext_cli.c.Cli.PptxError.PRESENTATION_LOAD_FAILED}: {detail}",
                exception=exc,
            )
        try:
            plan = cls._snapshot_presentation(presentation)
        except (TypeError, ValueError) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return r[flext_cli.p.Cli.PptxPresentationPlan].fail(
                f"{flext_cli.c.Cli.PptxError.RENDER_FAILED}: {detail}",
                exception=exc,
            )
        return r[flext_cli.p.Cli.PptxPresentationPlan].ok(plan)

    @classmethod
    def _snapshot_presentation(
        cls,
        presentation: PresentationType,
    ) -> flext_cli.p.Cli.PptxPresentationPlan:
        slides = tuple(
            flext_cli.m.Cli.PptxSlidePlan(
                title=slide.shapes.title.text if slide.shapes.title else "",
            )
            for slide in presentation.slides
        )
        properties: dict[str, str] = {}
        core_props = presentation.core_properties
        for key in ("author", "title", "subject", "keywords", "comments", "category"):
            value = getattr(core_props, key, None)
            if value:
                properties[key] = str(value)
        return flext_cli.m.Cli.PptxPresentationPlan(
            slides=slides,
            core_properties=MappingProxyType(properties),
        )


__all__: tuple[str, ...] = ("FlextCliUtilitiesPptxReader",)
