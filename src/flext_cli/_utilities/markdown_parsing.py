# AUTO-GENERATED FILE — Regenerate with: make check
"""Shared markdown-it-py parsers behind the ``u.Cli.markdown_*`` queries.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from markdown_it import MarkdownIt
    from markdown_it.token import Token


class _FlextCliUtilitiesMarkdownParsingEngine:
    """Calls to ``FlextCliUtilitiesMarkdownParsingEngine``."""

    @staticmethod
    def markdown_block_parser() -> MarkdownIt:
        """Return the shared parser restricted to the block structure.

        The part documents the rest.

        """
        from flext_cli._utilities._markdown_parsing import (
            FlextCliUtilitiesMarkdownParsingEngine,
        )

        part = FlextCliUtilitiesMarkdownParsingEngine
        return part.markdown_block_parser()

    @staticmethod
    def markdown_inline_walk(
        text: str,
        visit: Callable[[Token, int, str], None],
    ) -> None:
        """Visit inline children with their source line and preceding line text."""
        from flext_cli._utilities._markdown_parsing import (
            FlextCliUtilitiesMarkdownParsingEngine,
        )

        part = FlextCliUtilitiesMarkdownParsingEngine
        part.markdown_inline_walk(text, visit)

    @staticmethod
    def markdown_tokens(text: str) -> Sequence[Token]:
        """Parse one Markdown document into its block token stream.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._markdown_parsing import (
            FlextCliUtilitiesMarkdownParsingEngine,
        )

        part = FlextCliUtilitiesMarkdownParsingEngine
        return part.markdown_tokens(text)


class FlextCliUtilitiesMarkdownParsing(_FlextCliUtilitiesMarkdownParsingEngine):
    """Verbatim Markdown parsing operations."""


__all__: list[str] = ["FlextCliUtilitiesMarkdownParsing"]
