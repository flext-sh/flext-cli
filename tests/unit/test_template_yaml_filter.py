"""Round-trip YAML template values through both public renderers.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import pytest

import tests


class TestsFlextCliTemplateYamlFilter:
    """The YAML filter preserves values when nested in a rendered document."""

    @staticmethod
    @pytest.mark.parametrize("authenticated", [False, True])
    @pytest.mark.parametrize(
        "value",
        [
            "owner's\\module.py",
            "line\nbreak",
            "line\rbreak",
            "a\u00e7\u00e3o-\u6f22\u5b57",
            "emoji-\U0001f600",
            "delete-\x7f",
            "controls-\x80\x85\x9f",
            "line\x85break",
            "line\u2028break",
            "line\u2029break",
        ],
        ids=[
            "apostrophe-backslash",
            "line-feed",
            "carriage-return",
            "bmp-unicode",
            "astral-unicode",
            "delete-control",
            "c1-controls",
            "next-line",
            "line-separator",
            "paragraph-separator",
        ],
    )
    def test_yaml_filter_preserves_nested_values(
        value: str, *, authenticated: bool
    ) -> None:
        """YAML re-ingress retains every character supplied by the typed context."""
        template = (
            Path(__file__).resolve().parents[1]
            / "fixtures/template_yaml/mapping.yaml.j2"
        )
        context = tests.m.RootModel[dict[str, str]](root={"value": value})
        if authenticated:
            rendered = tests.tm.ok(
                tests.u.Cli.template_render_authenticated(template, context)
            ).rendered
        else:
            rendered = tests.tm.ok(tests.u.Cli.template_render(template, context))
        tests.tm.that(
            tests.tm.ok(tests.u.Cli.yaml_parse(rendered)),
            eq={"payload": {"value": value}},
        )
