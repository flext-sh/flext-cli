"""Behavioral tests for the ``flext_cli.constants`` public facade.

Every test asserts an invariant consumers depend on — mapping coverage,
template interpolation, glyph distinctness, and the runtime classification
behavior of the diagnostic classifiers. No owned value is restated as a
literal: the constants owner may change any value without breaking a test.

Modules tested: flext_cli.constants.FlextCliConstants (``c.Cli``)

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum

import pytest

import tests
from tests import c


class TestsFlextCliConstants:
    """Public-contract behavior of the flext-cli constants facade."""

    @staticmethod
    @pytest.mark.parametrize(
        "enum_cls",
        [
            c.Cli.MessageTypes,
            c.Cli.OutputFormats,
            c.Cli.LogVerbosity,
            c.Cli.ServiceStatus,
            c.Cli.CommandStatus,
        ],
    )
    def test_enum_values_matches_member_values(enum_cls: type[StrEnum]) -> None:
        """u.enum_values returns exactly the frozenset of member .value strings."""
        values = tests.u.enum_values(enum_cls)
        tests.tm.that(
            values,
            eq=frozenset(member.value for member in enum_cls.__members__.values()),
        )

    @staticmethod
    def test_table_formats_is_mapping_keyed_by_tabular_format() -> None:
        """TABLE_FORMATS maps a subset of TabularFormat members to descriptions."""
        table_formats = c.Cli.TABLE_FORMATS
        tests.tm.that(table_formats, is_=Mapping)
        tests.tm.that(table_formats, empty=False)
        for key, description in table_formats.items():
            tests.tm.ok(key in c.Cli.TabularFormat)
            tests.tm.that(description, is_=str)
            tests.tm.that(description, empty=False)

    @staticmethod
    @pytest.mark.parametrize(
        "message_map",
        [c.Cli.MESSAGE_STYLE_MAP, c.Cli.MESSAGE_EMOJI_MAP],
    )
    def test_message_maps_cover_every_message_type(
        message_map: Mapping[c.Cli.MessageTypes, object],
    ) -> None:
        """Style/emoji maps expose an entry for every MessageTypes member."""
        tests.tm.that(set(message_map), eq=set(c.Cli.MessageTypes))

    @staticmethod
    def test_format_error_template_interpolates_placeholder() -> None:
        """A templated error message interpolates its named placeholder."""
        rendered = c.Cli.ERR_INVALID_OUTPUT_FORMAT.format(format="qzz")
        tests.tm.that(rendered, contains="qzz")

    @staticmethod
    def test_status_emojis_are_distinct() -> None:
        """Each status emoji is a distinct non-empty glyph."""
        emojis = (
            c.Cli.EMOJI_SUCCESS,
            c.Cli.EMOJI_ERROR,
            c.Cli.EMOJI_WARNING,
            c.Cli.EMOJI_INFO,
            c.Cli.EMOJI_DEBUG,
        )
        for emoji in emojis:
            tests.tm.that(emoji, empty=False)
        tests.tm.that(len(set(emojis)), eq=len(emojis))

    @staticmethod
    def test_success_and_failure_symbols_differ() -> None:
        """Success and failure marks are different observable symbols."""
        tests.tm.that(c.Cli.SYMBOL_SUCCESS_MARK, empty=False)
        tests.tm.ok(c.Cli.SYMBOL_SUCCESS_MARK != c.Cli.SYMBOL_FAILURE_MARK)

    @staticmethod
    @pytest.mark.parametrize(
        ("message", "expected"),
        [
            ("No such option: --bad", True),
            ("Missing argument 'NAME'", True),
            ("Got unexpected extra argument", True),
            ("CLI exited with code 2", True),
            ("everything is fine", False),
            ("No such file or directory", False),
        ],
    )
    def test_cli_usage_error_classifier(message: str, *, expected: bool) -> None:
        """u.Cli.cli_usage_error flags CLI-usage diagnostics only."""
        tests.tm.that(tests.u.Cli.cli_usage_error(message), eq=expected)

    @staticmethod
    @pytest.mark.parametrize(
        ("address", "matches", "fullmatches"),
        [
            ("a@b.c", True, True),
            ("a@..b", True, True),
            ("a@b..", True, True),
            ("a@...", True, True),
            ("é@δ.界", True, True),
            ("a@b.c\n", True, False),
            ("a@.b", False, False),
            ("a@b.", False, False),
            ("a@..", False, False),
            ("a@@b.c", False, False),
            ("a@\u00a0b.c", False, False),
            ("a@b.c\r\n", False, False),
            pytest.param(
                "a@" + "." * 1024 + " ", False, False, id="long-invalid-domain"
            ),
        ],
    )
    def test_example_email_regex_preserves_matching_semantics(
        address: str, *, matches: bool, fullmatches: bool
    ) -> None:
        """Preserve the public example's dot, Unicode and final-newline semantics."""
        tests.tm.that(c.EXAMPLE_REGEX_EMAIL.match(address) is not None, eq=matches)
        tests.tm.that(
            c.EXAMPLE_REGEX_EMAIL.fullmatch(address) is not None, eq=fullmatches
        )
