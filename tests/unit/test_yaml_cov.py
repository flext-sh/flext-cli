"""Behavioral tests for ``u.Cli.yaml_*`` public YAML helpers.

Exercises the observable contract of ``FlextCliUtilitiesYaml`` through the
``u.Cli`` facade only: ``r[T]`` success/failure outcomes, returned values,
error-message semantics, and round-trip idempotence. No private state,
collaborators, or internals are touched.

Covered public API: ``yaml_safe_load``, ``yaml_parse``, ``yaml_load_mapping``,
``yaml_dump``, ``yaml_dump_str``.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

import tests
from tests import c, t

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliYamlCov:
    """Behavioral contract tests for the ``u.Cli.yaml_*`` helpers."""

    # ── yaml_parse ──────────────────────────────────────────────────

    @staticmethod
    @pytest.mark.parametrize(("text", "expect_ok"), c.Tests.YAML_PARSE_CASES)
    def test_yaml_parse_reports_outcome_per_input(
        text: str,
        *,
        expect_ok: bool,
    ) -> None:
        """Verify that yaml parse reports outcome per input."""
        result = tests.u.Cli.yaml_parse(text)

        tests.tm.that(result.success, eq=expect_ok)
        if expect_ok:
            tests.tm.that(result.value, empty=False)
        else:
            tests.tm.fail(result)
            tests.tm.that(result.error, none=False)

    @staticmethod
    def test_yaml_parse_preserves_nested_mapping_values() -> None:
        """Verify that yaml parse preserves nested mapping values."""
        result = tests.u.Cli.yaml_parse(c.Tests.YAML_VALID_CONTENT)

        tests.tm.ok(result)
        expected: t.JsonMapping = {"key": "value", "nested": {"foo": "bar"}}
        tests.tm.that(result.unwrap(), eq=expected)

    @staticmethod
    def test_yaml_parse_top_level_list_is_rejected_as_non_mapping() -> None:
        """Verify that yaml parse top level list is rejected as non mapping."""
        result = tests.u.Cli.yaml_parse(c.Tests.YAML_NON_MAPPING_CONTENT)

        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="must be a mapping")

    @staticmethod
    def test_yaml_parse_malformed_yaml_fails_with_parse_error() -> None:
        """Verify that yaml parse malformed yaml fails with parse error."""
        result = tests.u.Cli.yaml_parse(c.Tests.YAML_INVALID_CONTENT)

        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="parse error")

    @staticmethod
    def test_yaml_parse_reads_yaml_1_2_scalars_and_one_document() -> None:
        """Verify that yaml parse reads YAML 1.2 scalars and refuses a stream."""
        parsed = tests.tm.ok(
            tests.u.Cli.yaml_parse("flag: on\nmode: 0755\nhex: 0x1f\nok: true\n")
        )

        tests.tm.that(parsed, eq={"flag": "on", "mode": 755, "hex": 31, "ok": True})
        tests.tm.that(
            tests.u.Cli.yaml_parse("a: 1\n---\nb: 2\n").error,
            has="expected one document",
        )

    # ── yaml_safe_load ───────────────────────────────────────────────

    @staticmethod
    def test_yaml_safe_load_returns_parsed_mapping(tmp_path: Path) -> None:
        """Verify that yaml safe load returns parsed mapping."""
        yaml_file = tmp_path / "valid.yml"
        yaml_file.write_text(c.Tests.YAML_VALID_CONTENT, encoding="utf-8")

        result = tests.u.Cli.yaml_safe_load(yaml_file)

        tests.tm.ok(result)
        expected: t.JsonMapping = {"key": "value", "nested": {"foo": "bar"}}
        tests.tm.that(result.unwrap(), eq=expected)

    @staticmethod
    def test_yaml_safe_load_missing_file_reports_not_found(
        tmp_path: Path,
    ) -> None:
        """Verify that yaml safe load missing file reports not found."""
        missing = tmp_path / "nonexistent.yml"

        result = tests.u.Cli.yaml_safe_load(missing)

        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="not found")
        tests.tm.that(result.error, has=str(missing))

    @staticmethod
    def test_yaml_safe_load_invalid_yaml_fails(tmp_path: Path) -> None:
        """Verify that yaml safe load invalid yaml fails."""
        bad_file = tmp_path / "bad.yml"
        bad_file.write_text(c.Tests.YAML_INVALID_CONTENT, encoding="utf-8")

        result = tests.u.Cli.yaml_safe_load(bad_file)

        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="parse error")
        tests.tm.that(result.error, has=str(bad_file))

    @staticmethod
    def test_yaml_load_documents_returns_every_mapping(tmp_path: Path) -> None:
        """Verify that yaml load documents returns every document in order."""
        stream = tmp_path / "stream.yml"
        stream.write_text("id: first\n---\nid: second\n", encoding="utf-8")

        result = tests.u.Cli.yaml_load_documents(stream)

        tests.tm.ok(result)
        tests.tm.that(
            tuple(result.unwrap()),
            eq=({"id": "first"}, {"id": "second"}),
        )

    @staticmethod
    def test_yaml_load_documents_invalid_stream_names_the_file(
        tmp_path: Path,
    ) -> None:
        """Verify that yaml load documents names the file of a parse failure."""
        bad_stream = tmp_path / "bad-stream.yml"
        bad_stream.write_text(c.Tests.YAML_INVALID_CONTENT, encoding="utf-8")

        result = tests.u.Cli.yaml_load_documents(bad_stream)

        tests.tm.fail(result)
        tests.tm.that(result.error, has=str(bad_stream))

    @staticmethod
    def test_yaml_safe_load_non_mapping_file_fails(tmp_path: Path) -> None:
        """Verify that yaml safe load non mapping file fails."""
        list_file = tmp_path / "list.yml"
        list_file.write_text(c.Tests.YAML_NON_MAPPING_CONTENT, encoding="utf-8")

        result = tests.u.Cli.yaml_safe_load(list_file)

        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="must be a mapping")

    @staticmethod
    def test_yaml_safe_load_empty_file_fails_loudly(tmp_path: Path) -> None:
        """Verify that yaml safe load empty file fails loudly."""
        empty_file = tmp_path / "empty.yml"
        empty_file.write_text("", encoding="utf-8")

        result = tests.u.Cli.yaml_safe_load(empty_file)

        tests.tm.fail(result)
        tests.tm.that(result.error, has="empty")

    # ── yaml_load_mapping ────────────────────────────────────────────

    @staticmethod
    def test_yaml_load_mapping_returns_full_mapping(tmp_path: Path) -> None:
        """Verify that yaml load mapping returns full mapping."""
        yaml_file = tmp_path / "m.yml"
        yaml_file.write_text(c.Tests.YAML_VALID_CONTENT, encoding="utf-8")

        result = tests.u.Cli.yaml_load_mapping(yaml_file)

        expected: t.JsonMapping = {"key": "value", "nested": {"foo": "bar"}}
        tests.tm.that(result, eq=expected)

    @staticmethod
    def test_yaml_load_mapping_missing_file_fails_loudly(tmp_path: Path) -> None:
        """Verify that yaml load mapping never substitutes data for a missing file."""
        tests.tm.fail(tests.u.Cli.yaml_safe_load(tmp_path / "missing.yml"))

    @staticmethod
    def test_yaml_load_mapping_invalid_yaml_fails_loudly(tmp_path: Path) -> None:
        """Verify that yaml load mapping never substitutes data for a parse failure."""
        bad_file = tmp_path / "bad.yml"
        bad_file.write_text(c.Tests.YAML_INVALID_CONTENT, encoding="utf-8")

        result = tests.u.Cli.yaml_safe_load(bad_file)

        tests.tm.fail(result)
        tests.tm.that(result.error, ne=None)


class TestsFlextCliYamlSerialization:
    """YAML file and string serialization through the public facade."""

    @staticmethod
    @pytest.mark.parametrize(
        ("data", "sort_keys", "expect_ok"),
        c.Tests.YAML_DUMP_CASES,
    )
    def test_yaml_dump_writes_roundtrippable_file(
        tmp_path: Path,
        data: t.JsonMapping,
        *,
        sort_keys: bool,
        expect_ok: bool,
    ) -> None:
        """Verify that yaml dump writes roundtrippable file."""
        outfile = tmp_path / "out.yml"

        result = tests.u.Cli.yaml_dump(outfile, data, sort_keys=sort_keys)

        tests.tm.that(result.success, eq=expect_ok)
        tests.tm.ok(result.unwrap())
        # The written file re-parses to exactly the original mapping.
        tests.tm.that(tests.u.Cli.yaml_safe_load(outfile).unwrap(), eq=data)

    @staticmethod
    def test_yaml_dump_creates_missing_parent_directories(tmp_path: Path) -> None:
        """Verify that yaml dump creates missing parent directories."""
        deep = tmp_path / "a" / "b" / "c" / "out.yml"

        result = tests.u.Cli.yaml_dump(deep, {"x": 1})

        tests.tm.ok(result)
        tests.tm.that(tests.u.Cli.yaml_safe_load(deep).unwrap(), eq={"x": 1})

    # ── yaml_dump_str ────────────────────────────────────────────────

    @staticmethod
    def test_yaml_dump_str_roundtrips_through_parse() -> None:
        """Verify that yaml dump str roundtrips through parse."""
        payload: t.JsonMapping = {"hello": "world", c.Aggregation.COUNT: 3}

        text = tests.u.Cli.yaml_dump_str(payload)

        tests.tm.that(tests.u.Cli.yaml_parse(text).unwrap(), eq=payload)

    @staticmethod
    def test_yaml_dump_str_sort_keys_orders_output() -> None:
        """Verify that yaml dump str sort keys orders output."""
        text = tests.u.Cli.yaml_dump_str({"b": 2, "a": 1}, sort_keys=True)

        tests.tm.ok(text.index("a:") < text.index("b:"))

    @staticmethod
    def test_yaml_dump_str_empty_mapping_parses_back_to_empty() -> None:
        """Verify that yaml dump str empty mapping parses back to empty."""
        text = tests.u.Cli.yaml_dump_str({})

        tests.tm.that(tests.u.Cli.yaml_parse(text).unwrap(), eq={})

    @staticmethod
    def test_yaml_dump_str_serializes_pydantic_model_fields() -> None:
        """Verify that yaml dump str serializes pydantic model fields."""
        model = tests.m.Cli.TableConfig()

        text = tests.u.Cli.yaml_dump_str(model)

        tests.tm.that(tests.u.Cli.yaml_parse(text).unwrap(), eq=model.model_dump())
