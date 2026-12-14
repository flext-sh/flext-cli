"""Translate openpyxl visual styles into typed immutable models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from copy import copy
from typing import TYPE_CHECKING, cast

from flext_core import r
from openpyxl.styles import Alignment, Border, Font, GradientFill
from openpyxl.styles.fills import Fill, PatternFill, Stop

import flext_cli
from flext_cli import p

if TYPE_CHECKING:
    from openpyxl.styles import Color
    from openpyxl.styles.borders import Side
    from openpyxl.styles.styleable import StyleableObject


class FlextCliUtilitiesXlsxStyleReaders:
    """Validate external style proxies into the canonical visual models."""

    # NOTE (multi-agent, mro-j2yt.1): copy() is the documented openpyxl proxy
    # boundary; each copied component is runtime-checked before model ingress.
    @staticmethod
    def _color_spec(color: Color | None) -> p.Cli.XlsxColor | None:
        if color is None:
            return None
        value = color.value
        if color.type == "rgb" and isinstance(value, str):
            return flext_cli.m.Cli.XlsxRgbColor(value=value, tint=color.tint)
        if color.type == "indexed" and isinstance(value, int):
            return flext_cli.m.Cli.XlsxIndexedColor(value=value, tint=color.tint)
        if color.type == "theme" and isinstance(value, int):
            return flext_cli.m.Cli.XlsxThemeColor(value=value, tint=color.tint)
        if color.type == "auto" and isinstance(value, bool):
            return flext_cli.m.Cli.XlsxAutomaticColor(tint=color.tint)
        msg = f"Unsupported openpyxl color: type={color.type!r}, value={value!r}"
        raise ValueError(msg)

    @classmethod
    def _font_spec(cls, font: Font) -> p.Cli.XlsxFontSpec:
        # NOTE (multi-agent): openpyxl-stubs types size/bold/italic/underline as
        # unparameterized ``Alias`` descriptors (Unknown); the pinned
        # ``p.Cli.XlsxFontStyleSurface`` view carries the real runtime value
        # types (``t.Cli.XlsxUnderlineStyle`` for underline) consumed by the model.
        font_surface = cast("p.Cli.XlsxFontStyleSurface", font)
        return flext_cli.m.Cli.XlsxFontSpec.model_validate({
            "name": font.name,
            "size": font_surface.size,
            "bold": font_surface.bold,
            "italic": font_surface.italic,
            "strike": font.strike,
            "outline": font.outline,
            "shadow": font.shadow,
            "condense": font.condense,
            "extend": font.extend,
            "underline": font_surface.underline,
            "vertical_align": font.vertAlign,
            "color": cls._color_spec(font.color),
            "charset": font.charset,
            "family": font.family,
            "scheme": font.scheme,
        })

    @classmethod
    def _fill_spec(cls, fill: Fill) -> p.Cli.XlsxFillSpec:
        if isinstance(fill, PatternFill):
            return flext_cli.m.Cli.XlsxPatternFillSpec.model_validate({
                "pattern": fill.patternType,
                "foreground": cls._color_spec(fill.fgColor),
                "background": cls._color_spec(fill.bgColor),
            })
        if isinstance(fill, GradientFill):
            stops = tuple(
                flext_cli.m.Cli.XlsxGradientStop.model_validate({
                    "color": cls._color_spec(item.color)
                    or flext_cli.m.Cli.XlsxAutomaticColor(),
                    "position": item.position,
                })
                for item in fill.stop
                if isinstance(item, Stop)
            )
            return flext_cli.m.Cli.XlsxGradientFillSpec(
                mode=fill.type,
                degree=fill.degree,
                left=fill.left,
                right=fill.right,
                top=fill.top,
                bottom=fill.bottom,
                stops=stops,
            )
        msg = f"Unsupported openpyxl fill: {fill.__class__.__name__}"
        raise TypeError(msg)

    @classmethod
    def _side_spec(cls, side: Side | None) -> p.Cli.XlsxBorderSideSpec | None:
        if side is None:
            return None
        return flext_cli.m.Cli.XlsxBorderSideSpec.model_validate({
            "style": side.style,
            "color": cls._color_spec(side.color),
        })

    @classmethod
    def _border_spec(cls, border: Border) -> p.Cli.XlsxBorderSpec:
        return flext_cli.m.Cli.XlsxBorderSpec.model_validate({
            "left": cls._side_spec(border.left),
            "right": cls._side_spec(border.right),
            "top": cls._side_spec(border.top),
            "bottom": cls._side_spec(border.bottom),
            "start": cls._side_spec(border.start),
            "end": cls._side_spec(border.end),
            "diagonal": cls._side_spec(border.diagonal),
            "vertical": cls._side_spec(border.vertical),
            "horizontal": cls._side_spec(border.horizontal),
            "diagonal_up": border.diagonalUp,
            "diagonal_down": border.diagonalDown,
            "outline": border.outline,
        })

    @staticmethod
    def _alignment_spec(alignment: Alignment) -> p.Cli.XlsxAlignmentSpec:
        return flext_cli.m.Cli.XlsxAlignmentSpec(
            horizontal=alignment.horizontal,
            vertical=alignment.vertical,
            text_rotation=alignment.textRotation or 0,
            wrap_text=alignment.wrapText,
            shrink_to_fit=alignment.shrinkToFit,
            indent=alignment.indent,
            relative_indent=alignment.relativeIndent,
            justify_last_line=alignment.justifyLastLine,
            reading_order=alignment.readingOrder,
        )

    @classmethod
    def _visual_from_styleable(
        cls,
        value: StyleableObject,
    ) -> p.Result[p.Cli.XlsxVisualStyleSpec]:
        try:
            visual = cls._visual_from_styleable_unchecked(value)
        except (TypeError, flext_cli.m.ValidationError, ValueError) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return r[p.Cli.XlsxVisualStyleSpec].fail(detail)
        return r[p.Cli.XlsxVisualStyleSpec].ok(visual)

    @classmethod
    def _visual_from_styleable_unchecked(
        cls,
        value: StyleableObject,
    ) -> p.Cli.XlsxVisualStyleSpec:
        font = copy(value.font)
        fill = copy(value.fill)
        border = copy(value.border)
        alignment = copy(value.alignment)
        if not isinstance(font, Font):
            msg = "openpyxl font proxy copy is not Font"
            raise TypeError(msg)
        if not isinstance(fill, Fill):
            msg = "openpyxl fill proxy copy is not Fill"
            raise TypeError(msg)
        if not isinstance(border, Border):
            msg = "openpyxl border proxy copy is not Border"
            raise TypeError(msg)
        if not isinstance(alignment, Alignment):
            msg = "openpyxl alignment proxy copy is not Alignment"
            raise TypeError(msg)
        return flext_cli.m.Cli.XlsxVisualStyleSpec.model_validate({
            "font": cls._font_spec(font),
            "fill": cls._fill_spec(fill),
            "border": cls._border_spec(border),
            "alignment": cls._alignment_spec(alignment),
            "number_format": value.number_format,
        })


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxStyleReaders",)
