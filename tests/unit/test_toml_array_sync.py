"""Public contracts for preserving native TOML string-array comments.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import pytest
from tomlkit.items import Array

from tests import tm, u


class TestsFlextCliTomlArraySync:
    """Resize native arrays without losing authored source."""

    @staticmethod
    @pytest.mark.parametrize(
        ("expected", "comments"),
        [
            (["new", "keep", "added"], ("# first slot", "# second slot", "")),
            (["new"], ("# first slot",)),
            ([], ()),
        ],
        ids=("extend", "shorten", "empty"),
    )
    def test_string_array_resize_preserves_existing_comments_and_identity(
        expected: list[str],
        comments: tuple[str, ...],
    ) -> None:
        """Native slots retain their comments; standalone notes remain in place."""
        source = (
            "values = [\n"
            "  # before values\n"
            '  "old", # first slot\n'
            "  # between values\n"
            '  "keep" # second slot\n'
            "  # after values\n"
            "] # array\n"
        )
        document = tm.not_none(u.Cli.toml_parse_text(source))
        original = tm.not_none(u.Cli.toml_item_child(document, "values"))
        assert isinstance(original, Array)

        tm.that(
            u.Cli.toml_sync_string_list(document, "values", expected),
            eq=True,
        )
        rendered = u.Cli.toml_dumps(document)

        tm.that(
            tm.ok(u.Cli.toml_mapping_from_text_result(rendered))["values"],
            eq=expected,
        )
        tm.that(
            u.Cli.toml_array_item_comments(document, "values"),
            eq=comments,
        )
        for comment in (
            "# before values",
            "# between values",
            "# after values",
            "# array",
        ):
            tm.that(rendered, has=comment)
        assert u.Cli.toml_item_child(document, "values") is original
        tm.that(
            u.Cli.toml_sync_string_list(document, "values", expected),
            eq=False,
        )
        tm.that(u.Cli.toml_dumps(document), eq=rendered)
