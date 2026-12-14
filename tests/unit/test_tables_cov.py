"""Behavioral tests for the ``u.Cli.tables_*`` public table helpers.

Contract under test (from ``flext_cli._utilities.tables``):
    tables_normalize_mapping_row, tables_normalize_sequence_row,
    tables_resolve_config, tables_normalize_data, tables_render.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import pytest

import tests
from tests import c


class TestsFlextCliTables:
    """Observable-behavior tests for the public table-helper contract."""

    # ── tables_normalize_mapping_row ──────────────────────────────────

    @staticmethod
    def test_normalize_mapping_row_preserves_keys_and_json_values() -> None:
        """Verify that normalize mapping row preserves keys and json values."""
        row: tests.t.Cli.TableMappingRow = {"a": 1, "b": "hello"}
        result = tests.u.Cli.tables_normalize_data([row]).unwrap()[0]
        expected: tests.t.JsonMapping = {"a": 1, "b": "hello"}
        tests.tm.that(result, eq=expected)

    @staticmethod
    def test_normalize_mapping_row_preserves_json_null() -> None:
        """Verify that normalization preserves the JSON null contract."""
        result = tests.u.Cli.tables_normalize_data([{"key": None}]).unwrap()[0]
        tests.tm.that(result, eq={"key": None})

    @staticmethod
    def test_normalize_mapping_row_is_idempotent_on_json_values() -> None:
        """Verify that normalize mapping row is idempotent on json values."""
        row: tests.t.Cli.TableMappingRow = {"a": 1, "b": "x"}
        once = tests.u.Cli.tables_normalize_data([row]).unwrap()[0]
        twice = tests.u.Cli.tables_normalize_data([once]).unwrap()[0]
        tests.tm.ok(once == twice)

    # ── tables_normalize_sequence_row ─────────────────────────────────

    @staticmethod
    def test_normalize_sequence_row_preserves_length_and_order() -> None:
        """Verify that normalize sequence row preserves length and order."""
        result = tests.u.Cli.tables_normalize_data([[1, "text", True]]).unwrap()[0]
        expected: list[tests.t.JsonValue] = [1, "text", True]
        tests.tm.that(result, eq=expected)

    @staticmethod
    def test_normalize_sequence_row_empty_yields_empty_list() -> None:
        """Verify that normalize sequence row empty yields empty list."""
        tests.tm.that(tests.u.Cli.tables_normalize_data([[]]).unwrap()[0], eq=[])

    # ── tables_resolve_config ─────────────────────────────────────────

    @staticmethod
    def test_resolve_config_no_args_returns_default_model() -> None:
        """Verify that resolve config no args returns default model."""
        result = tests.u.Cli.tables_resolve_config()
        tests.tm.ok(result)
        tests.tm.that(result.unwrap(), is_=tests.m.Cli.TableConfig)

    @staticmethod
    def test_resolve_config_returns_same_instance_when_only_model_given() -> None:
        """Verify that resolve config returns same instance when only model given."""
        config = tests.m.Cli.TableConfig()
        result = tests.u.Cli.tables_resolve_config(config)
        tests.tm.ok(result.unwrap() is config)

    @staticmethod
    def test_resolve_config_applies_kwarg_override() -> None:
        """Verify that resolve config applies kwarg override."""
        result = tests.u.Cli.tables_resolve_config(
            table_format=c.Cli.TabularFormat.PLAIN
        )
        tests.tm.ok(result)
        tests.tm.that(result.unwrap().table_format, eq=c.Cli.TabularFormat.PLAIN)

    @staticmethod
    def test_resolve_config_merges_model_with_kwargs() -> None:
        """Verify that resolve config merges model with kwargs."""
        base = tests.m.Cli.TableConfig(title="orig")
        result = tests.u.Cli.tables_resolve_config(
            base,
            table_format=c.Cli.TabularFormat.PLAIN,
        )
        resolved = result.unwrap()
        tests.tm.that(resolved.title, eq="orig")
        tests.tm.that(resolved.table_format, eq=c.Cli.TabularFormat.PLAIN)

    @staticmethod
    def test_resolve_config_invalid_kwarg_fails_with_config_message() -> None:
        """Verify that resolve config invalid kwarg fails with config message."""
        result = tests.u.Cli.tables_resolve_config(not_a_field="oops")
        tests.tm.fail(result)
        tests.tm.that((result.error or ""), has="Invalid table configuration")
        tests.tm.that(result.exception, is_=c.ValidationError)

    # ── tables_normalize_data ─────────────────────────────────────────

    @staticmethod
    def test_normalize_data_mapping_becomes_key_value_rows() -> None:
        """Verify that normalize data mapping becomes key value rows."""
        data: tests.t.JsonMapping = {"key": "val", "num": 42}
        rows = list(tests.u.Cli.tables_normalize_data(data).unwrap())
        expected: list[tests.t.JsonMapping] = [
            {"Key": "key", "Value": "val"},
            {"Key": "num", "Value": 42},
        ]
        tests.tm.that(rows, eq=expected)

    @staticmethod
    def test_normalize_data_list_of_dicts_preserves_rows() -> None:
        """Verify that normalize data list of dicts preserves rows."""
        data: list[tests.t.JsonMapping] = [
            {"col1": "a", "col2": 1},
            {"col1": "b", "col2": 2},
        ]
        rows = list(tests.u.Cli.tables_normalize_data(data).unwrap())
        tests.tm.that(rows, eq=data)

    @staticmethod
    def test_normalize_data_list_of_lists_preserves_rows() -> None:
        """Verify that normalize data list of lists preserves rows."""
        rows = list(
            tests.u.Cli.tables_normalize_data([["a", "b"], ["c", "d"]]).unwrap()
        )
        tests.tm.that(rows, eq=[["a", "b"], ["c", "d"]])

    @staticmethod
    def test_normalize_data_empty_list_yields_no_rows() -> None:
        """Verify that normalize data empty list yields no rows."""
        tests.tm.that(list(tests.u.Cli.tables_normalize_data([]).unwrap()), eq=[])

    # NOTE: The malformed-input failure branch of ``tables_normalize_data``
    # (OUTPUT_TABLE_DATA_INVALID / OUTPUT_TABLE_ROW_INVALID) is only reachable by
    # passing values outside the declared ``t.Cli.TableDataSource`` contract
    # (e.g. a list of bare ints). Driving it would require a typing-suppression
    # comment, so it is intentionally left uncovered rather than faked. The
    # invalid-config error path is covered above via ``tables_resolve_config``.

    # ── tables_render ─────────────────────────────────────────────────

    @staticmethod
    def test_render_mapping_rows_includes_cell_values() -> None:
        """Verify that render mapping rows includes cell values."""
        config = tests.m.Cli.TableConfig(table_format=c.Cli.TabularFormat.PLAIN)
        rows: list[tests.t.JsonMapping] = [
            {"Name": "x", "Age": 1},
            {"Name": "y", "Age": 2},
        ]
        rendered = tests.u.Cli.tables_render(rows, config).unwrap()
        tests.tm.that(rendered, has="x")
        tests.tm.that(rendered, has="y")

    @staticmethod
    def test_render_sequence_rows_includes_cell_values() -> None:
        """Verify that render sequence rows includes cell values."""
        config = tests.m.Cli.TableConfig(table_format=c.Cli.TabularFormat.PLAIN)
        rows: list[list[tests.t.JsonValue]] = [["a", 1], ["b", 2]]
        rendered = tests.u.Cli.tables_render(rows, config).unwrap()
        tests.tm.that(rendered, has="a")
        tests.tm.that(rendered, has="b")

    @staticmethod
    def test_render_empty_rows_yields_string() -> None:
        """Verify that render empty rows yields string."""
        config = tests.m.Cli.TableConfig()
        result = tests.u.Cli.tables_render([], config)
        tests.tm.ok(result)
        tests.tm.that(result.unwrap(), is_=str)

    @staticmethod
    @pytest.mark.parametrize(
        "table_format",
        [
            c.Cli.TabularFormat.PLAIN,
            c.Cli.TabularFormat.SIMPLE,
            c.Cli.TabularFormat.GRID,
        ],
    )
    def test_render_succeeds_across_formats(
        table_format: c.Cli.TabularFormat,
    ) -> None:
        """Verify that render succeeds across formats."""
        config = tests.m.Cli.TableConfig(table_format=table_format)
        rows: list[tests.t.JsonMapping] = [{"K": "v"}]
        result = tests.u.Cli.tables_render(rows, config)
        tests.tm.ok(result)
        tests.tm.that(result.unwrap(), is_=str)
