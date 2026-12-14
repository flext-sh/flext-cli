"""Behavioral tests for the public CLI table helpers.

Exercises the observable contract of ``cli.format_table`` and ``cli.show_table``
only: the ``r[str]`` outcome, rendered content, header handling, failure paths,
invariants (idempotence, empty data), and console ordering. No implementation
detail (private attrs, internal collaborators) is touched.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Literal

import flext_infra
import pytest

import flext_cli
import tests
from tests import c, t


class TestsFlextCliTables:
    """Regression coverage for the public table helpers."""

    @staticmethod
    @pytest.mark.parametrize(
        ("data", "cells"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"name": "Alice", "age": 30},
                ("name", "Alice", "age", "30"),
                id="single-record-return-type",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"name": "Alice", "age": 30},
                ("name", "Alice", "age", "30"),
                id="single-record-cells",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                [{"col": "val1"}, {"col": "val2"}],
                ("col", "val1", "val2"),
                id="mapping-rows",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"a": 1, "b": 2},
                ("a", c.ParserBooleanToken.ONE, "b", "2"),
                id="mapping",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                [["col1", "col2"], ["a", "b"]],
                ("col1", "col2", "a", "b"),
                id="header-and-value-rows",
            ),
        ],
    )
    def test_format_table_renders_input_cells(
        data: t.Cli.TableDataSource,
        cells: t.StrTuple,
    ) -> None:
        """All previously separate payload shapes return text containing every cell."""
        rendered = tests.tm.ok(flext_cli.cli.format_table(data))
        tests.tm.that(rendered, is_=str)
        tests.tm.that(rendered, has=cells)

    @staticmethod
    def test_format_table_accepts_single_mapping_and_sequence_kwargs() -> None:
        """A single mapping plus list-based settings kwargs render successfully."""
        table: str = tests.tm.ok(
            flext_cli.cli.format_table(
                {"status": "ok", c.Aggregation.COUNT: 2},
                headers=["Field", "Value"],
                colalign=["left", "right"],
                table_format=c.Cli.TabularFormat.GRID,
            ),
        )
        tests.tm.that(table, has=["Field", "status", "ok"])

    @staticmethod
    def test_format_table_supports_headerless_mapping_rows() -> None:
        """Headerless rendering emits values but suppresses the column keys."""
        table: str = tests.tm.ok(
            flext_cli.cli.format_table(
                [{"identifier": "row-1", "display_name": "Alpha"}],
                show_header=False,
                table_format=c.Cli.TabularFormat.PLAIN,
            ),
        )
        tests.tm.that(table, has=["row-1", "Alpha"])
        tests.tm.fail("identifier" in table)

    @staticmethod
    @pytest.mark.parametrize(
        "table_format",
        [
            c.Cli.TabularFormat.TABLE,
            c.Cli.TabularFormat.GRID,
            c.Cli.TabularFormat.PLAIN,
            c.Cli.TabularFormat.SIMPLE,
            c.Cli.TabularFormat.PSQL,
        ],
    )
    def test_format_table_renders_row_values_across_formats(
        table_format: c.Cli.TabularFormat,
    ) -> None:
        """Every supported tabular format renders the underlying row values."""
        table: str = tests.tm.ok(
            flext_cli.cli.format_table(
                [{"name": "Alice", "status": "active"}],
                table_format=table_format,
            ),
        )
        tests.tm.that(table, has=["Alice", "active"])

    @staticmethod
    def test_format_table_renders_multiple_rows_in_order() -> None:
        """Multiple rows appear in their input order in the rendered output."""
        table: str = tests.tm.ok(
            flext_cli.cli.format_table(
                [{"n": "first"}, {"n": "second"}, {"n": "third"}],
                table_format=c.Cli.TabularFormat.PLAIN,
            ),
        )
        tests.tm.that(table, has=["first", "second", "third"])
        tests.tm.that(
            table.index("first") < table.index("second") < table.index("third"),
            eq=True,
        )

    @staticmethod
    @pytest.mark.parametrize(
        "empty_data",
        [
            flext_infra.FlextInfraTestRunner.nodes.param([], id="table-empty-list"),
            flext_infra.FlextInfraTestRunner.nodes.param({}, id="table-empty-mapping"),
            flext_infra.FlextInfraTestRunner.nodes.param([], id="service-empty-list"),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {}, id="service-empty-mapping"
            ),
        ],
    )
    def test_format_table_returns_empty_string_for_empty_data(
        empty_data: t.Cli.TableDataSource,
    ) -> None:
        """Empty input is a success carrying an empty rendered table."""
        table: str = tests.tm.ok(flext_cli.cli.format_table(empty_data))
        tests.tm.that(table, eq="")

    @staticmethod
    @pytest.mark.parametrize(
        ("rows", "table_format"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                [{"name": "Alice", "status": "active"}],
                c.Cli.TabularFormat.GRID,
                id="explicit-grid-rows",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"name": "Alice", "age": 30}, None, id="single-record"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"a": 1, "b": 2}, None, id="mapping"
            ),
        ],
    )
    def test_format_table_is_idempotent_for_identical_input(
        rows: t.Cli.TableDataSource,
        table_format: c.Cli.TabularFormat | None,
    ) -> None:
        """Rendering the same data twice yields byte-identical output."""
        config = (
            tests.m.Cli.TableConfig(table_format=table_format)
            if table_format is not None
            else tests.m.Cli.TableConfig()
        )
        first = tests.tm.ok(flext_cli.cli.format_table(rows, config))
        second = tests.tm.ok(flext_cli.cli.format_table(rows, config))
        tests.tm.ok(first == second)

    @staticmethod
    @pytest.mark.parametrize(
        ("data", "table_format", "marker", "route"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"a": 1, "b": 2}, c.Cli.TabularFormat.GRID, "+", "settings"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"a": 1, "b": 2}, c.Cli.TabularFormat.PIPE, "|", "settings"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"name": "Alice", "age": 30}, c.Cli.TabularFormat.GRID, "+", "model"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"name": "Alice", "age": 30}, c.Cli.TabularFormat.PIPE, "|", "model"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"name": "Alice", "age": 30}, c.Cli.TabularFormat.RST, "=", "model"
            ),
        ],
    )
    def test_format_table_honors_requested_format(
        data: t.Cli.TableDataSource,
        table_format: c.Cli.TabularFormat,
        marker: str,
        route: Literal["settings", "model"],
    ) -> None:
        """Both configuration routes preserve data and select the requested style."""
        config = tests.m.Cli.TableConfig(table_format=table_format)
        rendered = tests.tm.ok(
            flext_cli.cli.format_table(data, settings=config)
            if route == "settings"
            else flext_cli.cli.format_table(data, config)
        )
        tests.tm.that(rendered, has=marker)
        baseline = tests.m.Cli.TableConfig()
        if baseline.table_format != table_format:
            tests.tm.that(
                rendered, ne=tests.tm.ok(flext_cli.cli.format_table(data, baseline))
            )
        if route == "model":
            tests.tm.that(rendered, has="Alice")

    @staticmethod
    def test_format_table_accepts_config_via_keyword_argument() -> None:
        """A keyword field and an explicit config model produce the same output."""
        data: t.Cli.TableDataSource = {"name": "Alice", "age": 30}
        config = tests.m.Cli.TableConfig(table_format=c.Cli.TabularFormat.GRID)
        via_kwarg = tests.tm.ok(
            flext_cli.cli.format_table(data, table_format=c.Cli.TabularFormat.GRID)
        )
        tests.tm.that(
            via_kwarg, eq=tests.tm.ok(flext_cli.cli.format_table(data, config))
        )

    @staticmethod
    def test_format_table_title_is_not_embedded_in_returned_string() -> None:
        """The returned table body excludes its display-only title."""
        config = tests.m.Cli.TableConfig(title="My Report")
        rendered = tests.tm.ok(
            flext_cli.cli.format_table({"name": "Alice", "age": 30}, config)
        )
        tests.tm.that(rendered, lacks=config.title)

    @staticmethod
    def test_format_table_custom_headers_appear_in_output() -> None:
        """Supplied headers replace the configured default labels."""
        headers = ["K", "V"]
        rendered = tests.tm.ok(
            flext_cli.cli.format_table(
                {"a": 1}, tests.m.Cli.TableConfig(headers=headers)
            )
        )
        tests.tm.that(rendered, has=headers)

    @staticmethod
    @pytest.mark.parametrize("bad_format", ["invalid", "not-a-format", ""])
    def test_format_table_rejects_invalid_format_string(bad_format: str) -> None:
        """Invalid requested formats retain the public configuration diagnostic."""
        result = flext_cli.cli.format_table({"a": 1, "b": 2}, table_format=bad_format)
        tests.tm.fail(result, has=c.Cli.OUTPUT_TABLE_CONFIG_INVALID)

    @staticmethod
    def test_format_table_fails_on_unknown_configuration_kwarg() -> None:
        """An unrecognized config kwarg surfaces a validation failure, not a render."""
        error: str = tests.tm.fail(
            flext_cli.cli.format_table([{"name": "Alice"}], bogus_kwarg=1)
        )
        tests.tm.that(error, has=["table configuration", "bogus_kwarg"])

    @staticmethod
    def test_show_table_prints_title_before_rendered_table(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """show_table prints the title ahead of the rendered table body."""
        flext_cli.cli.show_table(
            {"service": "cli", "state": "ready"},
            headers=["Field", "Value"],
            title="Current State",
        )
        output = capsys.readouterr().out
        tests.tm.that(output, has=["Current State", "service"])
        tests.tm.ok(output.index("Current State") < output.index("service"))

    @staticmethod
    def test_show_table_reports_configuration_failure_to_console(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """An invalid configuration is surfaced on the console rather than raising."""
        flext_cli.cli.show_table([{"name": "Alice"}], bogus_kwarg=1)
        output = capsys.readouterr().out
        tests.tm.that(output, has=["bogus_kwarg"])

    @staticmethod
    @pytest.mark.parametrize(
        ("data", "title", "route", "cells"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"name": "Alice", "age": 30}, None, "keyword", (), id="return-none"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                [{"col": "val1"}, {"col": "val2"}],
                None,
                "keyword",
                ("val1", "val2"),
                id="mapping-row-output",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"name": "Alice", "age": 30},
                "Quarterly Numbers",
                "model",
                ("Quarterly Numbers", "Alice"),
                id="configured-title",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"a": 1, "b": 2},
                None,
                "keyword",
                ("a", c.ParserBooleanToken.ONE),
                id="mapping-output",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"a": 1, "b": 2},
                "My Title",
                "keyword",
                ("My Title", "a", c.ParserBooleanToken.ONE),
                id="keyword-title",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                [["col1", "col2"], ["a", "b"]],
                None,
                "keyword",
                ("col1", "a"),
                id="header-and-value-output",
            ),
        ],
    )
    def test_show_table_returns_none_and_renders_cells(
        capsys: t.Tests.CaptureFixture[str],
        data: t.Cli.TableDataSource,
        title: str | None,
        route: Literal["keyword", "model"],
        cells: t.StrTuple,
    ) -> None:
        """Each original display case uses one real console consumer workflow."""
        if route == "model":
            result = flext_cli.cli.show_table(
                data, tests.m.Cli.TableConfig(title=title)
            )
        elif title is not None:
            result = flext_cli.cli.show_table(data, title=title)
        else:
            result = flext_cli.cli.show_table(data)
        tests.tm.that(result, none=True)
        output = capsys.readouterr().out
        for cell in cells:
            tests.tm.that(output, has=cell)

    @staticmethod
    def test_show_table_emits_config_error_on_invalid_format(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """An invalid format is reported through the same public console boundary."""
        flext_cli.cli.show_table({"a": 1, "b": 2}, table_format="invalid")
        tests.tm.that(capsys.readouterr().out, has=c.Cli.OUTPUT_TABLE_CONFIG_INVALID)
