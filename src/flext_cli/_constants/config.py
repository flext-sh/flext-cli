"""FlextCliConstantsConfig - CLI config/template/schema constants (ADR-005).

Increments the core ``c.CONFIG_*`` defaults with CLI-specific template and
schema constants. flext-cli owns the advanced multi-format loader, Jinja2
templating, and JSON-Schema validation on top of flext-core's minimal layer.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import ClassVar


class FlextCliConstantsConfig:
    """SSOT for CLI config, template, and schema constants (ADR-005)."""

    TEMPLATE_SUFFIX: ClassVar[str] = ".j2"
    TEMPLATE_TRIM_BLOCKS: ClassVar[bool] = False
    TEMPLATE_LSTRIP_BLOCKS: ClassVar[bool] = False
    TEMPLATE_KEEP_TRAILING_NEWLINE: ClassVar[bool] = True
    TEMPLATE_FILTER_MARKDOWN_WRAP: ClassVar[str] = "markdown_wrap"
    "Jinja filter name wrapping Markdown prose to a width."
    TEMPLATE_FILTER_YAML: ClassVar[str] = "toyaml"
    "Jinja filter name serializing values through the YAML owner."
    ERR_TEMPLATE_RENDER_FAILED: ClassVar[str] = "template: render failed"
    ERR_TEMPLATE_NOT_FOUND: ClassVar[str] = "template: source not found"
    ERR_TEMPLATE_OUTPUT_ESCAPE: ClassVar[str] = (
        "template: output path escapes output_root"
    )
    ERR_SCHEMA_INVALID: ClassVar[str] = "schema: document failed validation"
    ERR_SCHEMA_READ_FAILED: ClassVar[str] = "schema: cannot read schema file"
    ERR_CONFIG_UNSUPPORTED_FORMAT: ClassVar[str] = "config: unsupported source format"
    ENV_EXPAND_MAX_PASSES: ClassVar[int] = 10
    "Strict expansion passes allowed before a value must reach a fixed point."


__all__: Sequence[str] = ("FlextCliConstantsConfig",)
