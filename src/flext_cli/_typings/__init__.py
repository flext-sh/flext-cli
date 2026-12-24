# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Typings package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._typings._docx import WD_PARAGRAPH_ALIGNMENT
    from flext_cli._typings._jinja2 import SandboxedEnvironment
    from flext_cli._typings._networkx import nx
    from flext_cli._typings._openpyxl import ConditionalFormatting, Rule
    from flext_cli._typings._ruamel import CommentedMap, CommentedSeq, CommentToken
    from flext_cli._typings.atomic_files import FlextCliTypesAtomicFiles
    from flext_cli._typings.base import FlextCliTypesBase
    from flext_cli._typings.domain import FlextCliTypesDomain
    from flext_cli._typings.pipeline import FlextCliTypesPipeline
    from flext_cli._typings.xlsx import FlextCliTypesXlsx


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "WD_PARAGRAPH_ALIGNMENT": "._docx",
    "CommentToken": "._ruamel",
    "CommentedMap": "._ruamel",
    "CommentedSeq": "._ruamel",
    "ConditionalFormatting": "._openpyxl",
    "FlextCliTypesAtomicFiles": ".atomic_files",
    "FlextCliTypesBase": ".base",
    "FlextCliTypesDomain": ".domain",
    "FlextCliTypesPipeline": ".pipeline",
    "FlextCliTypesXlsx": ".xlsx",
    "Rule": "._openpyxl",
    "SandboxedEnvironment": "._jinja2",
    "nx": "._networkx",
}
__all__ = (
    "WD_PARAGRAPH_ALIGNMENT",
    "CommentToken",
    "CommentedMap",
    "CommentedSeq",
    "ConditionalFormatting",
    "FlextCliTypesAtomicFiles",
    "FlextCliTypesBase",
    "FlextCliTypesDomain",
    "FlextCliTypesPipeline",
    "FlextCliTypesXlsx",
    "Rule",
    "SandboxedEnvironment",
    "nx",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
