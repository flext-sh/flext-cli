"""Template operations shared through ``u.Cli.template_*``.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._template.rendering import FlextCliUtilitiesTemplateRendering


class FlextCliUtilitiesTemplate(FlextCliUtilitiesTemplateRendering):
    """Generic Jinja2 render helpers (ADR-005 template SSOT)."""


__all__: list[str] = ["FlextCliUtilitiesTemplate"]
