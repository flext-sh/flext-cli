"""Public contracts for preserving native TOML string-array comments.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import pytest
from tomlkit.items import Array

import tests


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
        document = tests.tm.not_none(tests.u.Cli.toml_parse_text(source))
        original = tests.tm.not_none(tests.u.Cli.toml_item_child(document, "values"))
        assert isinstance(original, Array)

        tests.tm.that(
            tests.u.Cli.toml_sync_string_list(document, "values", expected),
            eq=True,
        )
        rendered = tests.u.Cli.toml_dumps(document)

        tests.tm.that(
            tests.tm.ok(tests.u.Cli.toml_mapping_from_text_result(rendered))["values"],
            eq=expected,
        )
        tests.tm.that(
            tests.u.Cli.toml_array_item_comments(document, "values"),
            eq=comments,
        )
        for comment in (
            "# before values",
            "# between values",
            "# after values",
            "# array",
        ):
            tests.tm.that(rendered, has=comment)
        assert tests.u.Cli.toml_item_child(document, "values") is original
        tests.tm.that(
            tests.u.Cli.toml_sync_string_list(document, "values", expected),
            eq=False,
        )
        tests.tm.that(tests.u.Cli.toml_dumps(document), eq=rendered)

    @staticmethod
    def test_sorted_string_array_preserves_existing_comments_and_identity() -> None:
        """Sorting retains native comment positions while changing real values."""
        source = (
            "values = [\n"
            "  # before values\n"
            '  "zoe", # first slot\n'
            "  # between values\n"
            '  "mia" # second slot\n'
            "  # after values\n"
            "] # array\n"
        )
        document = tests.tm.not_none(tests.u.Cli.toml_parse_text(source))
        original = tests.tm.not_none(tests.u.Cli.toml_item_child(document, "values"))
        assert isinstance(original, Array)
        expected = ("zoe", "anna")

        tests.tm.that(
            tests.u.Cli.toml_sync_string_list(
                document, "values", expected, sort_values=True
            ),
            eq=True,
        )
        rendered = tests.u.Cli.toml_dumps(document)

        tests.tm.that(
            tests.tm.ok(tests.u.Cli.toml_mapping_from_text_result(rendered))["values"],
            eq=["anna", "zoe"],
        )
        tests.tm.that(
            tests.u.Cli.toml_array_item_comments(document, "values"),
            eq=("# first slot", "# second slot"),
        )
        for comment in (
            "# before values",
            "# between values",
            "# after values",
            "# array",
        ):
            tests.tm.that(rendered, has=comment)
        assert tests.u.Cli.toml_item_child(document, "values") is original
        tests.tm.that(
            tests.u.Cli.toml_sync_string_list(
                document, "values", expected, sort_values=True
            ),
            eq=False,
        )
        tests.tm.that(tests.u.Cli.toml_dumps(document), eq=rendered)
