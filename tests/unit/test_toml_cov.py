"""Behavioral tests for the public ``u.Cli.toml_*`` TOML helpers.

Exercises the observable contract of the TOML utility facade exposed through
``u.Cli``: parse/serialize round-trips, mapping normalization, ``r``-typed
read/write outcomes, path building, and runtime type predicates.
No implementation detail (private attribute, internal collaborator, or
line-coverage poke) is asserted.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

import pytest

import tests
from tests import c

if TYPE_CHECKING:
    from collections.abc import Mapping
    from typing import ClassVar


if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliTomlCov:
    """Observable-behavior tests for the ``u.Cli.toml_*`` helpers."""

    _VALID_TOML = c.Tests.TOML_VALID_CONTENT
    _INVALID_TOML = c.Tests.TOML_INVALID_CONTENT
    _EXPECTED_MAPPING: ClassVar[Mapping[str, Mapping[str, Mapping[str, str]]]] = {
        "tool": {
            "flext": {"project": "my-project", "version": c.Tests.VERSION_VALID_SEMVER},
        },
    }

    # ── toml_parse_text ───────────────────────────────────────────────

    def test_parse_text_round_trips_valid_content(self) -> None:
        """Verify that parse text round trips valid content."""
        doc = tests.u.Cli.toml_parse_text(self._VALID_TOML)
        doc = tests.tm.not_none(doc)
        tests.tm.that(tests.u.Cli.toml_dumps(doc), eq=self._VALID_TOML)

    def test_parse_text_returns_none_on_invalid_content(self) -> None:
        """Verify that parse text returns none on invalid content."""
        tests.tm.that(tests.u.Cli.toml_parse_text(self._INVALID_TOML), none=True)

    @staticmethod
    def test_parse_text_treats_empty_as_valid_empty_document() -> None:
        """Verify that parse text treats empty as valid empty document."""
        doc = tests.u.Cli.toml_parse_text("")
        doc = tests.tm.not_none(doc)
        tests.tm.that(tests.u.Cli.toml_dumps(doc), eq="")

    # ── toml_mapping_from_text ────────────────────────────────────────

    def test_mapping_from_text_yields_nested_plain_mapping(self) -> None:
        """Verify that mapping from text yields nested plain mapping."""
        tests.tm.that(
            tests.u.Cli.toml_mapping_from_text(self._VALID_TOML),
            eq=self._EXPECTED_MAPPING,
        )

    def test_mapping_from_text_returns_none_on_invalid_content(self) -> None:
        """Verify that mapping from text returns none on invalid content."""
        tests.tm.that(tests.u.Cli.toml_mapping_from_text(self._INVALID_TOML), none=True)

    # ── toml_as_mapping ───────────────────────────────────────────────

    def test_as_mapping_unwraps_document_to_expected_dict(self) -> None:
        """Verify that as mapping unwraps document to expected dict."""
        doc = tests.u.Cli.toml_parse_text(self._VALID_TOML)
        doc = tests.tm.not_none(doc)
        tests.tm.that(tests.u.Cli.toml_as_mapping(doc), eq=self._EXPECTED_MAPPING)

    @staticmethod
    def test_as_mapping_returns_none_for_missing_source() -> None:
        """Verify that as mapping returns none for missing source."""
        tests.tm.that(tests.u.Cli.toml_as_mapping(None), none=True)

    # ── toml_as_string_list ───────────────────────────────────────────

    @staticmethod
    @pytest.mark.parametrize(
        ("items", "expected"),
        [(["x", "y"], ["x", "y"]), ([], []), (["solo"], ["solo"])],
    )
    def test_as_string_list_preserves_array_contents(
        items: Sequence[str],
        expected: Sequence[str],
    ) -> None:
        """Verify that as string list preserves array contents."""
        arr = tests.u.Cli.toml_array(items)
        tests.tm.that(list(tests.u.Cli.toml_as_string_list(arr)), eq=expected)

    @staticmethod
    def test_as_string_list_returns_empty_for_none() -> None:
        """Verify that as string list returns empty for none."""
        tests.tm.that(list(tests.u.Cli.toml_as_string_list(None)), eq=[])

    # ── toml_dot_path ─────────────────────────────────────────────────

    @staticmethod
    @pytest.mark.parametrize(
        ("parts", "expected"),
        [
            (("section",), "section"),
            (("tool", "flext", "name"), "tool.flext.name"),
            (("tool", "", "name"), "tool.name"),
            ((), ""),
        ],
    )
    def test_dot_path_joins_non_empty_segments(
        parts: tuple[str, ...],
        expected: str,
    ) -> None:
        """Verify that dot path joins non empty segments."""
        tests.tm.that(tests.u.Cli.toml_dot_path(*parts), eq=expected)

    # ── toml_read / toml_read_document / toml_read_json ───────────────

    @staticmethod
    def test_read_returns_none_for_missing_file(tmp_path: Path) -> None:
        """Verify that read returns none for missing file."""
        tests.tm.that(tests.u.Cli.toml_read(tmp_path / "nonexistent.toml"), none=True)

    def test_read_parses_existing_file_contents(self, tmp_path: Path) -> None:
        """Verify that read parses existing file contents."""
        path = tmp_path / "test.toml"
        path.write_text(self._VALID_TOML)
        doc = tests.u.Cli.toml_read(path)
        doc = tests.tm.not_none(doc)
        tests.tm.that(tests.u.Cli.toml_as_mapping(doc), eq=self._EXPECTED_MAPPING)

    def test_read_document_success_carries_parsed_document(
        self,
        tmp_path: Path,
    ) -> None:
        """Verify that read document success carries parsed document."""
        path = tmp_path / "test.toml"
        path.write_text(self._VALID_TOML)
        result = tests.u.Cli.toml_read_document(path)
        tests.tm.ok(result)
        tests.tm.that(
            tests.u.Cli.toml_as_mapping(result.value), eq=self._EXPECTED_MAPPING
        )

    @staticmethod
    def test_read_document_fails_for_missing_file(tmp_path: Path) -> None:
        """Verify that read document fails for missing file."""
        result = tests.u.Cli.toml_read_document(tmp_path / "missing.toml")
        tests.tm.fail(result)
        tests.tm.that(result.error, empty=False)

    def test_read_json_success_returns_plain_mapping(self, tmp_path: Path) -> None:
        """Verify that read json success returns plain mapping."""
        path = tmp_path / "test.toml"
        path.write_text(self._VALID_TOML)
        result = tests.u.Cli.toml_read_json(path)
        tests.tm.ok(result)
        tests.tm.that(result.value, eq=self._EXPECTED_MAPPING)

    @staticmethod
    def test_read_json_fails_for_missing_file(tmp_path: Path) -> None:
        """Verify that read json fails for missing file."""
        result = tests.u.Cli.toml_read_json(tmp_path / "missing.toml")
        tests.tm.fail(result)
        tests.tm.that(result.error, empty=False)

    # ── toml_write_document / toml_write_mapping ──────────────────────

    def test_write_document_round_trips_through_read(self, tmp_path: Path) -> None:
        """Verify that write document round trips through read."""
        doc = tests.u.Cli.toml_parse_text(self._VALID_TOML)
        doc = tests.tm.not_none(doc)
        path = tmp_path / "out.toml"

        result = tests.u.Cli.toml_write_document(path, doc)

        tests.tm.ok(result)
        tests.tm.that(tests.u.Cli.toml_read_json(path).value, eq=self._EXPECTED_MAPPING)

    @staticmethod
    def test_write_mapping_round_trips_through_read(tmp_path: Path) -> None:
        """Verify that write mapping round trips through read."""
        payload: tests.t.JsonMapping = {"key": "value", c.Aggregation.COUNT: 7}
        path = tmp_path / "out.toml"

        result = tests.u.Cli.toml_write_mapping(path, payload)

        tests.tm.ok(result)
        tests.tm.that(tests.u.Cli.toml_read_json(path).value, eq=payload)

    # ── toml_document_from_mapping ────────────────────────────────────

    @staticmethod
    def test_document_from_mapping_preserves_data_on_round_trip() -> None:
        """Verify that document from mapping preserves data on round trip."""
        payload = {"name": "flext", "version": c.Tests.VERSION_COMPATIBLE}
        doc = tests.u.Cli.toml_document_from_mapping(payload)
        tests.tm.that(tests.u.Cli.toml_as_mapping(doc), eq=payload)


class TestsFlextCliTomlConstruction:
    """Native constructors, predicates and fragmented table preservation."""

    @staticmethod
    def test_document_constructor_produces_document() -> None:
        """Verify that document constructor produces document."""
        doc = tests.u.Cli.toml_document()
        tests.tm.that(tests.u.Cli.toml_dumps(doc), eq="")

    @staticmethod
    def test_table_constructor_is_recognized_as_table() -> None:
        """Verify that table constructor is recognized as table."""
        tests.tm.ok(tests.u.Cli.toml_is_table(tests.u.Cli.toml_table()))

    @staticmethod
    def test_aot_constructor_is_recognized_as_aot() -> None:
        """Verify that aot constructor is recognized as aot."""
        tests.tm.ok(tests.u.Cli.toml_is_aot(tests.u.Cli.toml_aot()))

    @staticmethod
    def test_array_constructor_round_trips_to_string_list() -> None:
        """Verify that array constructor round trips to string list."""
        arr = tests.u.Cli.toml_array(["a", "b", "c"])
        tests.tm.ok(tests.u.Cli._toml_is_item(arr))
        tests.tm.that(list(tests.u.Cli.toml_as_string_list(arr)), eq=["a", "b", "c"])

    @staticmethod
    def test_predicates_reject_non_toml_values() -> None:
        """Verify that predicates reject non toml values."""
        tests.tm.fail(tests.u.Cli.toml_is_table("not a toml value"))
        tests.tm.fail(tests.u.Cli.toml_is_aot("not a toml value"))
        tests.tm.fail(tests.u.Cli._toml_is_item("not a toml value"))

    @staticmethod
    def test_table_child_reads_out_of_order_fragmented_table() -> None:
        """Consolidate a fragmented (out-of-order) table child on read."""
        # A [project] table split by an intervening top-level table is valid
        # TOML; tomlkit represents it as an OutOfOrderTableProxy. toml_table_child
        # must consolidate it into a normal, fully readable table.
        fragmented = (
            '[project]\nname = "demo"\n\n'
            '[build-system]\nrequires = ["hatchling"]\n\n'
            '[project.optional-dependencies]\nextra = ["pkg"]\n'
        )
        doc = tests.tm.not_none(tests.u.Cli.toml_parse_text(fragmented))
        project = tests.tm.not_none(tests.u.Cli.toml_table_child(doc, "project"))
        tests.tm.that(tests.u.Cli.toml_value(project, "name"), eq="demo")
        extras = tests.tm.not_none(
            tests.u.Cli.toml_table_child(project, "optional-dependencies")
        )
        tests.tm.that(
            list(tests.u.Cli.toml_as_string_list(extras["extra"])), eq=["pkg"]
        )

    @staticmethod
    def test_ensure_table_consolidates_out_of_order_table_without_data_loss() -> None:
        """Consolidate a fragmented table instead of overwriting it empty."""
        # toml_ensure_table targets a section for mutation. When that section is
        # fragmented (out-of-order), it must keep every existing entry rather
        # than replace the proxy with a fresh empty table (silent data loss).
        fragmented = (
            f'[project]\nname = "demo"\nversion = "{c.Tests.VERSION_VALID_SEMVER}"\n\n'
            '[build-system]\nrequires = ["hatchling"]\n\n'
            '[project.optional-dependencies]\nextra = ["pkg"]\n'
        )
        doc = tests.tm.not_none(tests.u.Cli.toml_parse_text(fragmented))
        table = tests.u.Cli.toml_ensure_table(doc, "project")
        tests.tm.that(tests.u.Cli.toml_value(table, "name"), eq="demo")
        tests.tm.that(
            tests.u.Cli.toml_value(table, "version"), eq=c.Tests.VERSION_VALID_SEMVER
        )
        rendered = tests.tm.not_none(
            tests.u.Cli.toml_parse_text(tests.u.Cli.toml_dumps(doc))
        )
        preserved = tests.tm.not_none(tests.u.Cli.toml_table_child(rendered, "project"))
        tests.tm.that(tests.u.Cli.toml_value(preserved, "name"), eq="demo")

    @staticmethod
    @pytest.mark.parametrize(
        ("source", "path", "table_header", "sibling_header"),
        [
            pytest.param(
                "[tool.uv.sources.member] # source header\n"
                "path = 'member' # source leaf\n"
                "editable = true\n\n"
                "[tool.uv.workspace] # workspace header\n"
                "members = [] # workspace leaf\n",
                ("tool", "uv", "sources"),
                "[tool.uv.sources.member]",
                "[tool.uv.workspace]",
                id="implicit-source",
            ),
            pytest.param(
                '[project] # project header\nname = "demo" # project leaf\n'
                f'version = "{c.Tests.VERSION_VALID_SEMVER}"\n\n'
                "[build-system] # build header\n"
                'requires = ["hatchling"] # build leaf\n\n'
                "[project.optional-dependencies] # extras header\n"
                'extra = ["pkg"] # extras leaf\n',
                ("project",),
                "[project]",
                "[build-system]",
                id="fragmented-project",
            ),
        ],
    )
    def test_ensure_path_preserves_consolidated_table_position_and_content(
        source: str,
        path: tuple[str, ...],
        table_header: str,
        sibling_header: str,
    ) -> None:
        """Keep tables in place with their contents and a live mutable result."""
        document = tests.tm.not_none(tests.u.Cli.toml_parse_text(source))
        original = tests.tm.not_none(tests.u.Cli.toml_as_mapping(document))
        table = tests.u.Cli.toml_ensure_path(document, path)
        rendered = tests.u.Cli.toml_dumps(document)
        tests.tm.that(tests.u.Cli.toml_as_mapping(document), eq=original)
        tests.tm.ok(rendered.index(table_header) < rendered.index(sibling_header))
        for line in source.splitlines():
            if line:
                tests.tm.ok(line in rendered)
        reparsed = tests.tm.not_none(tests.u.Cli.toml_parse_text(rendered))
        tests.u.Cli.toml_ensure_path(reparsed, path)
        tests.tm.that(tests.u.Cli.toml_dumps(reparsed), eq=rendered)
        tests.tm.ok(
            tests.u.Cli.toml_sync_value(table, "description", "edited through result")
        )
        edited = tests.tm.not_none(
            tests.u.Cli.toml_parse_text(tests.u.Cli.toml_dumps(document))
        )
        edited_table = tests.tm.not_none(tests.u.Cli.toml_table_path(edited, path))
        tests.tm.that(
            tests.u.Cli.toml_value(edited_table, "description"),
            eq="edited through result",
        )
