"""Translate typed visual style models into openpyxl objects.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_cli import t
from flext_cli._utilities._xlsx import engine

if TYPE_CHECKING:
    from flext_cli import p


class FlextCliUtilitiesXlsxStyleBuilders:
    """Build external visual styles only from validated model fields."""

    # NOTE (multi-agent, mro-j2yt.1): protection is deliberately absent from
    # every builder and is applied only by the worksheet protection adapter.
    @staticmethod
    def _color(spec: p.Cli.XlsxColor | None) -> t.Cli.XlsxEngineColor | None:
        if spec is None:
            return None
        if spec.kind == "rgb":
            return engine.Color(rgb=spec.value, tint=spec.tint)
        if spec.kind == "indexed":
            return engine.Color(indexed=spec.value, tint=spec.tint)
        if spec.kind == "theme":
            return engine.Color(theme=spec.value, tint=spec.tint)
        return engine.Color(auto=True, tint=spec.tint)

    @classmethod
    def _font(cls, spec: p.Cli.XlsxFontSpec) -> t.Cli.XlsxEngineFont:
        return engine.Font(
            name=spec.name,
            size=spec.size,
            bold=spec.bold,
            italic=spec.italic,
            strikethrough=spec.strike,
            outline=spec.outline,
            shadow=spec.shadow,
            condense=spec.condense,
            extend=spec.extend,
            underline=spec.underline,
            vertAlign=spec.vertical_align,
            color=cls._color(spec.color),
            charset=spec.charset,
            family=spec.family,
            scheme=spec.scheme,
        )

    @classmethod
    def _fill(
        cls, spec: p.Cli.XlsxFillSpec
    ) -> t.Cli.XlsxEnginePatternFill | t.Cli.XlsxEngineGradientFill:
        if spec.kind == "pattern":
            foreground = cls._color(spec.foreground)
            background = cls._color(spec.background)
            return engine.PatternFill(
                patternType=spec.pattern,
                fgColor=foreground if foreground is not None else engine.Color(),
                bgColor=background if background is not None else engine.Color(),
            )
        stops = tuple(
            engine.Stop(
                color=cls._color(item.color) or engine.Color(), position=item.position
            )
            for item in spec.stops
        )
        return engine.GradientFill(
            type=spec.mode,
            degree=spec.degree,
            left=spec.left,
            right=spec.right,
            top=spec.top,
            bottom=spec.bottom,
            stop=stops,
        )

    @classmethod
    def _side(
        cls, spec: p.Cli.XlsxBorderSideSpec | None
    ) -> t.Cli.XlsxEngineSide | None:
        if spec is None:
            return None
        return engine.Side(style=spec.style, color=cls._color(spec.color))

    @classmethod
    def _border(cls, spec: p.Cli.XlsxBorderSpec) -> t.Cli.XlsxEngineBorder:
        return engine.Border(
            left=cls._side(spec.left),
            right=cls._side(spec.right),
            top=cls._side(spec.top),
            bottom=cls._side(spec.bottom),
            start=cls._side(spec.start),
            end=cls._side(spec.end),
            diagonal=cls._side(spec.diagonal),
            vertical=cls._side(spec.vertical),
            horizontal=cls._side(spec.horizontal),
            diagonalUp=spec.diagonal_up,
            diagonalDown=spec.diagonal_down,
            outline=spec.outline,
        )

    @staticmethod
    def _alignment(spec: p.Cli.XlsxAlignmentSpec) -> t.Cli.XlsxEngineAlignment:
        return engine.Alignment(
            horizontal=spec.horizontal,
            vertical=spec.vertical,
            textRotation=spec.text_rotation,
            wrapText=spec.wrap_text,
            shrinkToFit=spec.shrink_to_fit,
            indent=spec.indent,
            relativeIndent=spec.relative_indent,
            justifyLastLine=spec.justify_last_line,
            readingOrder=spec.reading_order,
        )

    @classmethod
    def _named_style(cls, spec: p.Cli.XlsxNamedStyleSpec) -> t.Cli.XlsxEngineNamedStyle:
        visual = spec.visual
        return engine.NamedStyle(
            name=spec.name,
            font=cls._font(visual.font),
            fill=cls._fill(visual.fill),
            border=cls._border(visual.border),
            alignment=cls._alignment(visual.alignment),
            number_format=visual.number_format,
        )


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxStyleBuilders",)
