"""Behavioral contract tests for the ``u.Cli.tables_*`` public surface.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence

import flext_infra
import pytest

import tests
from tests import p, t, u


class TestsFlextCliTablesBranchCov:
    """Assert the observable contract of the ``u.Cli`` table helpers."""

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def two_column_config() -> p.Cli.TableConfig:
        """Return a minimal two-column table configuration.

        Returns:
            A minimal two-column table configuration.

        """
        return tests.m.Cli.TableConfig(headers=("Key", "Value"))

    @staticmethod
    def test_normalize_mapping_input_yields_key_value_rows() -> None:
        """Verify that normalize mapping input yields key value rows."""
        result = u.Cli.tables_normalize_data({"alpha": 1, "beta": 2})

        tests.tm.ok(result)
        expected: list[t.JsonMapping] = [
            {"Key": "alpha", "Value": 1},
            {"Key": "beta", "Value": 2},
        ]
        tests.tm.that(result.unwrap(), eq=expected)

    @staticmethod
    def test_normalize_sequence_of_mapping_rows_preserves_row_shape() -> None:
        """Verify that normalize sequence of mapping rows preserves row shape."""
        result = u.Cli.tables_normalize_data([{"Key": "a", "Value": 1}])

        tests.tm.ok(result)
        expected: list[t.JsonMapping] = [{"Key": "a", "Value": 1}]
        tests.tm.that(result.unwrap(), eq=expected)

    @staticmethod
    def test_normalize_sequence_of_sequence_rows_produces_lists() -> None:
        """Verify that normalize sequence of sequence rows produces lists."""
        result = u.Cli.tables_normalize_data([["a", 1], ["b", 2]])

        tests.tm.ok(result)
        expected: list[list[t.JsonValue]] = [["a", 1], ["b", 2]]
        tests.tm.that(result.unwrap(), eq=expected)

    @staticmethod
    def test_normalize_empty_sequence_yields_empty_rows() -> None:
        """Verify that normalize empty sequence yields empty rows."""
        result = u.Cli.tables_normalize_data([])

        tests.tm.ok(result)
        tests.tm.that(result.unwrap(), eq=[])

    @staticmethod
    @pytest.mark.parametrize("bad_data", [["abc"], ["x", "y"], [["ok", 1], "bad-row"]])
    def test_normalize_rejects_string_rows_as_data_invalid(
        bad_data: t.Cli.TableDataSource,
    ) -> None:
        """Verify that normalize rejects string rows as data invalid."""
        result = u.Cli.tables_normalize_data(bad_data)

        tests.tm.fail(result)
        tests.tm.that((result.error or ""), has=tests.c.Cli.OUTPUT_TABLE_DATA_INVALID)
        tests.tm.that(result.exception, is_=tests.c.ValidationError)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            tests.c.ValidationError
        ) as raised:
            _ = result.unwrap()
        tests.tm.that(raised.value is result.exception, truth=True)

    @staticmethod
    def test_render_returns_string_containing_cell_values(
        two_column_config: p.Cli.TableConfig,
    ) -> None:
        """Verify that render returns string containing cell values."""
        result = u.Cli.tables_render([{"Key": "a", "Value": 1}], two_column_config)

        tests.tm.ok(result)
        rendered = result.unwrap()
        tests.tm.that(rendered, is_=str)
        tests.tm.that(rendered, has="Key")
        tests.tm.that(rendered, has="a")

    @staticmethod
    def test_render_trims_overlong_colalign_to_column_count() -> None:
        """Verify that render trims overlong colalign to column count."""
        settings = tests.m.Cli.TableConfig(
            headers=("Key", "Value"),
            colalign=("left", "right", "center"),
        )

        result = u.Cli.tables_render([{"Key": "a", "Value": 1}], settings)

        tests.tm.ok(result)
        tests.tm.that(result.unwrap(), is_=str)

    @staticmethod
    def test_render_without_header_omits_header_labels() -> None:
        """Verify that render without header omits header labels."""
        result = u.Cli.tables_render(
            [["a", 1]],
            tests.m.Cli.TableConfig(show_header=False, headers=("col1", "col2")),
        )

        tests.tm.ok(result)
        rendered = result.unwrap()
        tests.tm.that(rendered, lacks="col1")
        tests.tm.that(rendered, has="a")

    @staticmethod
    def test_render_empty_rows_still_succeeds(
        two_column_config: p.Cli.TableConfig,
    ) -> None:
        """Verify that render empty rows still succeeds."""
        result = u.Cli.tables_render([], two_column_config)

        tests.tm.ok(result)
        tests.tm.that(result.unwrap(), is_=str)

    @staticmethod
    def test_render_is_idempotent_for_same_input(
        two_column_config: p.Cli.TableConfig,
    ) -> None:
        """Verify that render is idempotent for same input."""
        rows: Sequence[t.Cli.TableRow] = [{"Key": "a", "Value": 1}]

        first = u.Cli.tables_render(rows, two_column_config)
        second = u.Cli.tables_render(rows, two_column_config)

        tests.tm.ok(first)
        tests.tm.ok(second)
        tests.tm.that(first.unwrap(), eq=second.unwrap())

    @staticmethod
    def test_resolve_config_returns_provided_settings_unchanged(
        two_column_config: p.Cli.TableConfig,
    ) -> None:
        """Verify that resolve config returns provided settings unchanged."""
        result = u.Cli.tables_resolve_config(two_column_config)

        tests.tm.ok(result)
        tests.tm.that(result.unwrap().headers, eq=("Key", "Value"))

    @staticmethod
    def test_resolve_config_reports_invalid_override_as_failure(
        two_column_config: p.Cli.TableConfig,
    ) -> None:
        """Verify that resolve config reports invalid override as failure."""
        result = u.Cli.tables_resolve_config(two_column_config, show_header="nope")

        tests.tm.fail(result)
        tests.tm.that((result.error or ""), has=tests.c.Cli.OUTPUT_TABLE_CONFIG_INVALID)

    @staticmethod
    def test_normalize_then_render_round_trips_mapping_source(
        two_column_config: p.Cli.TableConfig,
    ) -> None:
        """Verify that normalize then render round trips mapping source."""
        normalized = u.Cli.tables_normalize_data({"alpha": 1})
        tests.tm.ok(normalized)

        rendered = u.Cli.tables_render(normalized.unwrap(), two_column_config)

        tests.tm.ok(rendered)
        tests.tm.that(rendered.unwrap(), has="alpha")
