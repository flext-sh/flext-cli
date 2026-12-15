"""Behavioral tests for the public CLI option helpers on ``u.Cli``.

Every assertion targets an observable contract of the public helpers:
annotation resolution, atom normalization, string-sequence detection,
field-default resolution, option-spec construction and argument reordering.
No private state, collaborator spying, or patching is used.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest

import tests
from tests import m, t


class TestsFlextCliOptions:
    """Exercise the public option helpers exposed through ``u.Cli``."""

    class _OptionSettings(m.BaseModel):
        """Settings model used to exercise public default normalization."""

        output_path: Path = Path("reports/output.json")
        tags: Sequence[str] = ("lint", "typecheck")
        flags: Mapping[str, bool] = m.Field(default_factory=lambda: {"debug": True})

    @staticmethod
    @pytest.mark.parametrize(
        ("annotation", "expected"),
        [(str | None, str), (str | int, str), (dict[str, int], str), (int, int)],
    )
    def test_resolve_typer_annotation_maps_scalars_unions_and_collections(
        annotation: t.Cli.RuntimeAnnotation,
        expected: type,
    ) -> None:
        """Verify that resolve typer annotation maps scalars unions and collections."""
        tests.tm.ok(tests.u.Cli.resolve_typer_annotation(annotation) is expected)

    @staticmethod
    @pytest.mark.parametrize("annotation", [Sequence[str], set[str], frozenset[str]])
    def test_resolve_typer_annotation_maps_string_collections_to_list_of_str(
        annotation: t.Cli.RuntimeAnnotation,
    ) -> None:
        """String sequences and sets become repeated options typed ``list[str]``."""
        tests.tm.that(tests.u.Cli.resolve_typer_annotation(annotation), eq=list[str])

    @staticmethod
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            (Path("reports/out.json"), "reports/out.json"),
            (["lint", "test"], ("lint", "test")),
            (("lint", "test"), ("lint", "test")),
            ("plain", "plain"),
            (42, 42),
            (True, True),
            ({"bad": "value"}, None),
            ([1, 2, 3], None),
        ],
    )
    def test_normalize_cli_atom_returns_typer_ready_value_or_none(
        value: t.Cli.CliDefaultSource,
        expected: t.Cli.DefaultAtom | None,
    ) -> None:
        """Verify that normalize cli atom returns typer ready value or none."""
        tests.tm.that(tests.u.Cli.normalize_cli_atom(value), eq=expected)

    @staticmethod
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            (("lint", "test"), True),
            (["lint", "test"], True),
            ((), True),
            (Path("reports/out.json"), False),
            ("lint", False),
            (b"lint", False),
            ((1, 2), False),
        ],
        ids=["tuple", "list", "empty", "path", "text", "bytes", "integers"],
    )
    def test_string_sequence_recognizes_only_str_sequences(
        value: t.Cli.CliDefaultSource,
        *,
        expected: bool,
    ) -> None:
        """Verify that is string sequence recognizes only str sequences."""
        tests.tm.ok(tests.u.Cli.string_sequence(value) is expected)

    def test_field_default_prefers_settings_scalar_over_field_metadata(self) -> None:
        """Verify that field default prefers settings scalar over field metadata."""
        settings = self._OptionSettings()
        fields = self._OptionSettings.model_fields

        tests.tm.that(
            tests.u.Cli.field_default("output_path", fields["output_path"], settings)
            == "reports/output.json",
            eq=True,
        )

    def test_field_default_normalizes_sequence_field_to_tuple(self) -> None:
        """Verify that field default normalizes sequence field to tuple."""
        settings = self._OptionSettings()
        fields = self._OptionSettings.model_fields

        tests.tm.that(
            tests.u.Cli.field_default("tags", fields["tags"], settings),
            eq=("lint", "typecheck"),
        )

    def test_field_default_renders_mapping_field_as_json_text(self) -> None:
        """A mapping default is the JSON text that decodes to the same entries."""
        settings = self._OptionSettings()
        fields = self._OptionSettings.model_fields

        default = tests.u.Cli.field_default("flags", fields["flags"], settings)

        tests.tm.ok(isinstance(default, str))
        tests.tm.that(
            tests.u.Cli.JSON_VALUE_ADAPTER.validate_json(str(default)),
            eq=settings.flags,
        )

    def test_field_default_falls_back_to_field_metadata_without_settings(self) -> None:
        """Verify that field default falls back to field metadata without settings."""
        fields = self._OptionSettings.model_fields

        tests.tm.that(
            tests.u.Cli.field_default("output_path", fields["output_path"], None)
            == "reports/output.json",
            eq=True,
        )

    @staticmethod
    def test_build_option_registers_aliases_and_short_flag_from_spec() -> None:
        """Verify that build option registers aliases and short flag from spec."""
        option = tests.u.Cli.build_option("project", {"project": {"short": "p"}})

        declarations = option.declarations
        declarations = tests.tm.not_none(declarations)
        tests.tm.that(declarations, has="--project")
        tests.tm.that(declarations, has="--projects")
        tests.tm.that(declarations, has="-p")

    @staticmethod
    def test_build_option_reads_canonical_registry_contract() -> None:
        """Verify that build option reads canonical registry contract."""
        option = tests.u.Cli.build_option("debug", tests.c.Cli.CLI_PARAM_REGISTRY)

        declarations = option.declarations
        declarations = tests.tm.not_none(declarations)
        tests.tm.that(declarations, has="--debug")

    @staticmethod
    def test_reorder_prefixed_options_moves_shared_flags_after_subcommand() -> None:
        """Verify that reorder prefixed options moves shared flags after subcommand."""
        reordered = tests.u.Cli.reorder_prefixed_options(
            ["--debug", "--log-level", "DEBUG", "check", "--all"],
            bool_options=("--debug",),
            value_options=("--log-level",),
        )

        tests.tm.that(
            reordered, eq=["check", "--debug", "--log-level", "DEBUG", "--all"]
        )

    @staticmethod
    def test_reorder_prefixed_options_handles_equals_joined_value_option() -> None:
        """Verify that reorder prefixed options handles equals joined value option."""
        reordered = tests.u.Cli.reorder_prefixed_options(
            ["--log-level=DEBUG", "check", "--all"],
            bool_options=("--debug",),
            value_options=("--log-level",),
        )

        tests.tm.that(reordered, eq=["check", "--log-level=DEBUG", "--all"])

    @staticmethod
    @pytest.mark.parametrize("args", [["check", "--all"], []])
    def test_reorder_prefixed_options_is_identity_without_leading_prefixes(
        args: Sequence[str],
    ) -> None:
        """Verify that reorder prefixed options is identity without leading prefixes."""
        tests.tm.that(
            tests.u.Cli.reorder_prefixed_options(
                args,
                bool_options=("--debug",),
                value_options=("--log-level",),
            )
            == args,
            eq=True,
        )

    @staticmethod
    def test_reorder_prefixed_options_is_idempotent() -> None:
        """Verify that reorder prefixed options is idempotent."""
        once = tests.u.Cli.reorder_prefixed_options(
            ["--debug", "check", "--all"],
            bool_options=("--debug",),
            value_options=("--log-level",),
        )
        twice = tests.u.Cli.reorder_prefixed_options(
            once,
            bool_options=("--debug",),
            value_options=("--log-level",),
        )

        tests.tm.that(once, eq=twice)
