# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Utilities. Markdown Parsing package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._utilities._markdown_parsing.dialect import (
        FlextCliUtilitiesMarkdownDialect,
    )
    from flext_cli._utilities._markdown_parsing.engine import (
        FlextCliUtilitiesMarkdownParsingEngine,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliUtilitiesMarkdownDialect": ".dialect",
    "FlextCliUtilitiesMarkdownParsingEngine": ".engine",
}
__all__ = ("FlextCliUtilitiesMarkdownDialect", "FlextCliUtilitiesMarkdownParsingEngine")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
