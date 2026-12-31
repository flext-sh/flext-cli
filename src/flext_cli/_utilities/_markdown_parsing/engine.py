"""Shared markdown-it-py parsers behind the ``u.Cli.markdown_*`` queries.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from functools import cache
from typing import TYPE_CHECKING

from flext_cli import c
from flext_cli._utilities._markdown_parsing import FlextCliUtilitiesMarkdownDialect

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from markdown_it import MarkdownIt
    from markdown_it.token import Token


class FlextCliUtilitiesMarkdownParsingEngine:
    """Parse Markdown and walk its inline tokens."""

    @staticmethod
    def markdown_tokens(text: str) -> Sequence[Token]:
        """Parse one Markdown document into its block token stream.

        Returns:
            The parsed block tokens.

        """
        return FlextCliUtilitiesMarkdownDialect.parser().parse(text)

    @staticmethod
    @cache
    def markdown_block_parser() -> MarkdownIt:
        """Return the shared parser restricted to the block structure.

        Fences are block tokens: the core ``inline`` stage never contributes
        to them, so a fence inventory parses only the block structure.

        Returns:
            The cached block-only ``MarkdownIt`` instance.

        """
        parser = FlextCliUtilitiesMarkdownDialect.VerbatimMarkdownIt(
            c.Cli.MARKDOWN_PARSER_PRESET,
        )
        parser.enable(list(c.Cli.MARKDOWN_PARSER_RULES))
        parser.core.ruler.disable(c.Cli.MARKDOWN_INLINE_CORE_RULE)
        return parser

    @staticmethod
    def markdown_inline_walk(
        text: str,
        visit: Callable[[Token, int, str], None],
    ) -> None:
        """Visit inline children with their source line and preceding line text."""
        for block in FlextCliUtilitiesMarkdownParsingEngine.markdown_tokens(text):
            if (
                block.type != c.Cli.MarkdownTokenType.INLINE
                or block.map is None
                or not block.children
            ):
                continue
            line = block.map[0] + 1
            prefix = ""
            for child in block.children:
                if child.type in c.Cli.MARKDOWN_LINE_BREAK_TOKENS:
                    line += 1
                    prefix = ""
                    continue
                visit(child, line, prefix)
                source: object = child.meta.get(c.Cli.MARKDOWN_MULTILINE_CODE_SOURCE)
                if isinstance(source, str):
                    line += source.count("\n")
                    prefix = source.rpartition("\n")[2]
                else:
                    prefix += child.content


__all__: list[str] = ["FlextCliUtilitiesMarkdownParsingEngine"]
