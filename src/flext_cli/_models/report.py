r"""Unified report models.

A report is the one document every FLEXT tool can emit about a run: a title, a
verdict, the sections of measured items and the evidence behind each. The
models validate the payload once, at the boundary, and the renderer reuses
them; nothing downstream re-checks a field.

The line patterns exclude every character that can start a new Markdown block
(``\\r``, ``\\n``, the Unicode separators U+2028/U+2029, NEL, vertical tab,
form feed and the file/group/record separators), so a value cannot inject a
heading, list item or fake status marker.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Annotated, Literal

from flext_core import m

_LINE = r"^[^\r\n\u2028\u2029\x85\x0b\x0c\x1c-\x1e]+$"
_TEXT = r"^[^\r\n\u2028\u2029\x85\x0b\x0c\x1c-\x1e]*$"


class FlextCliModelsReport:
    """Report payload models, exposed flat in ``m.Cli.*``."""

    class _Normalized(m.FrozenModel):
        """Frozen model whose string fields are stripped at the boundary."""

        @m.field_validator("*", mode="before")
        @classmethod
        def _strip(cls, value: object) -> object:
            return value.strip() if isinstance(value, str) else value

    class ReportItem(_Normalized):
        """One measured item and the evidence behind it."""

        item: Annotated[
            str,
            m.Field(min_length=1, pattern=_LINE, description="Item label."),
        ]
        status: Literal["ok", "warn", "fail", "info"]
        evidence: Annotated[
            str,
            m.Field(pattern=_TEXT, description="Evidence, one line."),
        ] = ""

        @m.field_validator("status", mode="before")
        @classmethod
        def _lower_status(cls, value: object) -> object:
            return value.lower() if isinstance(value, str) else value

    class ReportSection(_Normalized):
        """One named group of measured items."""

        name: Annotated[
            str,
            m.Field(min_length=1, pattern=_LINE, description="Section name."),
        ]
        items: tuple[FlextCliModelsReport.ReportItem, ...] = m.Field(
            default=(),
            strict=False,
            description="Measured items.",
        )

    class Report(_Normalized):
        """A validated report ready to render."""

        title: Annotated[
            str,
            m.Field(min_length=1, pattern=_LINE, description="Report title."),
        ]
        status: Literal["ok", "warn", "fail"]
        summary: Annotated[
            str,
            m.Field(pattern=_TEXT, description="Optional one-line summary."),
        ] = ""
        sections: tuple[FlextCliModelsReport.ReportSection, ...] = m.Field(
            default=(),
            strict=False,
            description="Measured sections.",
        )

        @m.field_validator("status", mode="before")
        @classmethod
        def _lower_status(cls, value: object) -> object:
            return value.lower() if isinstance(value, str) else value


__all__: tuple[str, ...] = ("FlextCliModelsReport",)
