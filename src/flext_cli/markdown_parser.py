"""Shared markdown-it-py parsers behind the ``u.Cli.markdown_*`` queries.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from functools import cache
from typing import TYPE_CHECKING, override

from markdown_it import MarkdownIt
from markdown_it.rules_inline import backtick

import flext_cli

if TYPE_CHECKING:
    pass


if TYPE_CHECKING:
    from markdown_it.rules_inline import StateInline


class FlextCliMarkdownParser:
    """Create the verbatim Markdown parser on first use."""

    class VerbatimMarkdownIt(MarkdownIt):
        """Parser that keeps link destinations exactly as authored."""

        @override
        def normalizeLink(self, url: str) -> str:
            return url

        @override
        def validateLink(self, url: str) -> bool:
            return True

    @staticmethod
    def _markdown_backtick(state: StateInline, *, silent: bool) -> bool:
        """Retain physical lines before markdown-it folds them into spaces.

        Returns:
            Whether the native backtick rule consumed the input.

        """
        start = state.pos
        matched = backtick(state, silent=silent)
        if matched and not silent and "\n" in state.src[start : state.pos]:
            token = state.tokens[-1]
            width = len(token.markup)
            source = state.src[start + width : state.pos - width]
            if len(token.content) < len(source):
                source = source.removesuffix(" ")
            token.meta[flext_cli.c.Cli.MARKDOWN_MULTILINE_CODE_SOURCE] = source
        return matched

    @staticmethod
    @cache
    def parser() -> MarkdownIt:
        """Return the shared parser aligned with the generated MkDocs dialect.

        Returns:
            The cached ``MarkdownIt`` instance.

        """
        parser = FlextCliMarkdownParser.VerbatimMarkdownIt(
            flext_cli.c.Cli.MARKDOWN_PARSER_PRESET,
        )
        parser.inline.ruler.at(
            flext_cli.c.Cli.MARKDOWN_BACKTICKS_RULE,
            lambda state, silent: FlextCliMarkdownParser._markdown_backtick(
                state, silent=silent
            ),
        )
        return parser.enable(list(flext_cli.c.Cli.MARKDOWN_PARSER_RULES))


__all__: list[str] = ["FlextCliMarkdownParser"]
