# AUTO-GENERATED FILE — Regenerate with: make check
"""Public utility boundary for template rendering.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from jinja2.sandbox import SandboxedEnvironment

    from flext_cli import p


class _FlextCliUtilitiesTemplateEngine:
    """Calls to ``FlextCliUtilitiesTemplateEngine``."""

    @staticmethod
    def template_capture_sources(
        paths: Sequence[Path],
    ) -> p.Result[tuple[p.Cli.AtomicFileState, ...]]:
        """Capture declared Jinja imports through the existing native loader.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._template import FlextCliUtilitiesTemplateEngine

        part = FlextCliUtilitiesTemplateEngine
        return part.template_capture_sources(paths)

    @staticmethod
    def template_environment(search_path: Path) -> SandboxedEnvironment:
        """Return the process-wide strict, sandboxed engine for a directory.

        The part documents the rest.

        """
        from flext_cli._utilities._template import FlextCliUtilitiesTemplateEngine

        part = FlextCliUtilitiesTemplateEngine
        return part.template_environment(search_path)

    @staticmethod
    def template_render(path: Path, context: p.BaseModel) -> p.Result[str]:
        """Render a ``templates/*.j2`` file with ``context`` → ``r[str]``.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._template import FlextCliUtilitiesTemplateEngine

        part = FlextCliUtilitiesTemplateEngine
        return part.template_render(path, context)

    @staticmethod
    def template_render_authenticated(
        path: Path,
        context: p.BaseModel,
        *,
        source_states: Sequence[p.Cli.AtomicFileState] | None = None,
    ) -> p.Result[p.Cli.AuthenticatedTemplateRender]:
        """Render only descriptor-authenticated bytes and return all source states.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._template import FlextCliUtilitiesTemplateEngine

        part = FlextCliUtilitiesTemplateEngine
        return part.template_render_authenticated(
            path, context, source_states=source_states
        )

    @staticmethod
    def template_render_dir(
        templates_root: Path,
        output_root: Path,
        context: p.BaseModel,
        entries: Sequence[p.Cli.TemplateRenderEntry],
        *,
        options: p.Cli.TemplateRenderOptions | None = None,
    ) -> p.Result[p.Cli.TemplateRenderReport]:
        """Render every entry from ``templates_root`` into ``output_root``.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._template import FlextCliUtilitiesTemplateEngine

        part = FlextCliUtilitiesTemplateEngine
        return part.template_render_dir(
            templates_root, output_root, context, entries, options=options
        )


class FlextCliUtilitiesTemplate(_FlextCliUtilitiesTemplateEngine):
    """Publish the native template operations."""


__all__: list[str] = ["FlextCliUtilitiesTemplate"]
