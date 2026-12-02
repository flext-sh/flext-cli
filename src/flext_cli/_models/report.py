"""Unified report models.

A report is the one document every FLEXT tool can emit about a run: a title, a
verdict, the sections of measured items and the evidence behind each. The
models validate the payload once, at the boundary, and the renderer reuses
them; nothing downstream re-checks a field.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Annotated, Literal

from flext_core import m


class FlextCliModelsReport:
    """Report payload models, exposed flat in ``m.Cli.*``."""

    class ReportItem(m.FrozenModel):
        """One measured item and the evidence behind it."""

        item: Annotated[
            str,
            m.Field(min_length=1, pattern=r"^[^\r\n]+$", description="Item label."),
        ]
        status: Literal["ok", "warn", "fail", "info"]
        evidence: Annotated[
            str,
            m.Field(pattern=r"^[^\r\n]*$", description="Evidence, one line."),
        ] = ""

    class ReportSection(m.FrozenModel):
        """One named group of measured items."""

        name: Annotated[
            str,
            m.Field(min_length=1, pattern=r"^[^\r\n]+$", description="Section name."),
        ]
        items: tuple[FlextCliModelsReport.ReportItem, ...] = m.Field(
            default=(),
            strict=False,
            description="Measured items.",
        )

    class Report(m.FrozenModel):
        """A validated report ready to render."""

        title: Annotated[
            str,
            m.Field(min_length=1, pattern=r"^[^\r\n]+$", description="Report title."),
        ]
        status: Literal["ok", "warn", "fail"]
        summary: Annotated[
            str,
            m.Field(pattern=r"^[^\r\n]*$", description="Optional one-line summary."),
        ] = ""
        sections: tuple[FlextCliModelsReport.ReportSection, ...] = m.Field(
            default=(),
            strict=False,
            description="Measured sections.",
        )


__all__: tuple[str, ...] = ("FlextCliModelsReport",)
