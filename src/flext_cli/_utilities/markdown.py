"""Compose the Markdown operations behind ``u.Cli.markdown_*``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities import FlextCliUtilitiesMarkdownLinks
from flext_cli._utilities._markdown import FlextCliUtilitiesMarkdownStructure


class FlextCliUtilitiesMarkdown(
    FlextCliUtilitiesMarkdownLinks,
    FlextCliUtilitiesMarkdownStructure,
):
    """Inspect, link and rewrite Markdown documents."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesMarkdown",)
