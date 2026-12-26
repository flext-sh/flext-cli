"""Behavioral tests for filesystem helpers exposed via ``cli`` and ``u.Cli``.

Exercises the public file-IO contract (text/json round-trips, typed JSON model
reads, file copy/delete, and directory creation)
through the published ``cli`` service functions and ``u.Cli`` utility surface.
Every assertion checks observable behavior: returned values, the ``r[T]``
success/failure outcome, and on-disk state read back through the public API.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from flext_infra import FlextInfraTestRunner

from flext_cli import cli
from tests import m, tm, u

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliFilesCov:
    """Public file-IO contract of ``cli`` file helpers and ``u.Cli``."""

    @staticmethod
    def test_write_then_read_text_round_trips_content(tmp_path: Path) -> None:
        """Verify that write then read text round trips content."""
        path = tmp_path / "test.txt"
        tm.ok(u.Cli.files_write_text(path, "hello world"))
        read_result = u.Cli.files_read_text(path)
        tm.ok(read_result, eq="hello world")

    @staticmethod
    def test_read_text_fails_for_missing_file(tmp_path: Path) -> None:
        """Verify that read text fails for missing file."""
        tm.fail(u.Cli.files_read_text(tmp_path / "missing.txt"))

    @staticmethod
    def test_write_text_fails_for_unwritable_path(tmp_path: Path) -> None:
        """Verify that write text fails for unwritable path.

        The parent crosses a regular file, so the write fails for any user,
        root included, and nothing is written outside ``tmp_path``.
        """
        blocker = tmp_path / "blocker"
        blocker.write_text("not a directory", encoding="utf-8")
        tm.fail(u.Cli.files_write_text(blocker / "x" / "file.txt", "x"))

    @staticmethod
    def test_write_then_read_json_round_trips(tmp_path: Path) -> None:
        """Verify that write then read json round trips."""
        path = tmp_path / "data.json"
        tm.ok(cli.write_json_file(path, {"key": "value"}))
        read_result = cli.read_json_file(path)
        tm.ok(read_result, eq={"key": "value"})

    @staticmethod
    def test_read_json_fails_for_missing_file(tmp_path: Path) -> None:
        """Verify that read json fails for missing file."""
        tm.fail(cli.read_json_file(tmp_path / "missing.json"))

    @staticmethod
    def test_read_json_model_parses_into_typed_model(tmp_path: Path) -> None:
        """Verify that read json model parses into typed model."""
        path = tmp_path / "opts.json"
        path.write_text('{"indent": 4, "sort_keys": true}', encoding="utf-8")
        result = cli.read_json_model(path, m.Cli.JsonWriteOptions)
        tm.ok(result)
        tm.that(result.value.indent, eq=4)
        tm.ok(result.value.sort_keys)

    @staticmethod
    @pytest.mark.parametrize(
        ("content", "valid"),
        [
            ('{"host": "localhost", "port": 5432}', True),
            ('{"host": "localhost", "port": "5432"}', False),
            ('{"host": "localhost", "port": true}', False),
            ('{"host": "localhost"}', False),
            ('{"host":', False),
        ],
    )
    def test_read_json_model_respects_declared_strictness(
        tmp_path: Path, content: str, *, valid: bool
    ) -> None:
        """The file transport must not relax the consumer model's contract."""
        path = tmp_path / "service.json"
        path.write_text(content, encoding="utf-8")
        result = cli.read_json_model(path, m.Tests.YamlService)
        tm.that(result.success, eq=valid)
        if valid:
            tm.that(result.value, eq=m.Tests.YamlService.model_validate_json(content))
        else:
            tm.that(result.exception, is_=m.ValidationError)
            with FlextInfraTestRunner.nodes.raises(m.ValidationError) as raised:
                _ = result.value
            tm.ok(raised.value is result.exception)

    @staticmethod
    def test_read_json_model_retains_missing_file_cause(tmp_path: Path) -> None:
        """A typed JSON read retains the native filesystem failure and cause."""
        path = tmp_path / "missing.json"
        result = cli.read_json_model(path, m.Tests.YamlService)
        tm.fail(result)
        exception = result.exception
        tm.that(exception, is_=FileNotFoundError)
        if isinstance(exception, FileNotFoundError):
            tm.that(exception.filename, eq=str(path))
        with FlextInfraTestRunner.nodes.raises(FileNotFoundError) as raised:
            _ = result.value
        tm.ok(raised.value is exception)

    @staticmethod
    @pytest.mark.parametrize(
        ("operation", "content", "valid"),
        [
            ("files_read_yaml_model", "host: localhost\nport: 5432\n", True),
            ("files_read_yaml_model", "host: localhost\n", False),
            ("files_read_yaml_model", "host: [\n", False),
        ],
    )
    def test_marked_yaml_model_read_warns_and_keeps_its_contract(
        tmp_path: Path, operation: str, content: str, *, valid: bool
    ) -> None:
        """The marked signature names its replacement and still returns a model."""
        path = tmp_path / "service.yaml"
        path.write_text(content, encoding="utf-8")
        with pytest.warns(DeprecationWarning, match=rf"^compat: u\.Cli\.{operation} "):
            result = getattr(u.Cli, operation)(path, m.Tests.YamlService)
        tm.that(result.success, eq=valid)
        if valid:
            tm.that(result.value, eq=m.Tests.YamlService(host="localhost", port=5432))

    @staticmethod
    @pytest.mark.parametrize(
        ("operation", "contents", "valid"),
        [
            (
                "files_read_yaml_model_chain",
                ("host: remote\nport: 5432\n", "host: localhost\n"),
                True,
            ),
            ("files_read_yaml_model_chain", (), False),
            ("files_read_yaml_model_chain", ("host: [\n", "port: 5432\n"), False),
            ("files_read_yaml_model_chain", ("port: 5432\n", "host: [\n"), False),
            ("files_read_yaml_model_chain", ("port: 1\n", "port: x\n"), False),
        ],
    )
    def test_marked_yaml_model_chain_warns_and_keeps_its_contract(
        tmp_path: Path, operation: str, contents: tuple[str, ...], *, valid: bool
    ) -> None:
        """Later sources override earlier ones before one final validation."""
        paths = tuple(tmp_path / f"{index}.yaml" for index in range(len(contents)))
        for path, content in zip(paths, contents, strict=True):
            path.write_text(content, encoding="utf-8")
        with pytest.warns(DeprecationWarning, match=rf"^compat: u\.Cli\.{operation} "):
            result = getattr(u.Cli, operation)(paths, m.Tests.YamlService)
        tm.that(result.success, eq=valid)
        if valid:
            tm.that(result.value, eq=m.Tests.YamlService(host="localhost", port=5432))

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.parametrize(
        "line_break", ["\n", "\r\n"], ids=["lf", "crlf"]
    )
    def test_csv_round_trip_preserves_multiline_cells(line_break: str) -> None:
        """Preserve embedded line endings through the public CSV contract."""
        rows = [["name", "value"], ["item", f"first{line_break}second"]]

        tm.ok(u.Cli.csv_loads(u.Cli.csv_dumps(rows)), eq=rows)

    @staticmethod
    def test_copy_file_duplicates_content_to_destination(tmp_path: Path) -> None:
        """Verify that copy file duplicates content to destination."""
        src = tmp_path / "src.txt"
        dst = tmp_path / "dst.txt"
        src.write_text("content", encoding="utf-8")
        tm.ok(cli.copy_file(src, dst))
        tm.that(dst.read_text(encoding="utf-8"), eq="content")

    @staticmethod
    def test_delete_removes_existing_file(tmp_path: Path) -> None:
        """Verify that delete removes existing file."""
        path = tmp_path / "to_delete.txt"
        path.write_text("bye", encoding="utf-8")
        tm.ok(u.Cli.files_delete(path))
        tm.fail(path.exists())

    @staticmethod
    def test_delete_is_idempotent_for_missing_file(tmp_path: Path) -> None:
        """Verify that delete is idempotent for missing file."""
        tm.ok(u.Cli.files_delete(tmp_path / "missing.txt"))

    @staticmethod
    def test_file_assertions_check_the_file_predicate_first(tmp_path: Path) -> None:
        """Preserve the first failure when both requested properties disagree."""
        path = tmp_path / "record.txt"
        path.touch()
        regular = m.Cli.FileAssertionOptions(is_file=True, is_dir=False)
        directory = m.Cli.FileAssertionOptions(is_file=False, is_dir=True)

        tm.that(u.Cli.files_assert_exists(path, options=regular), eq=path)
        tm.that(u.Cli.files_assert_exists(tmp_path, options=directory), eq=tmp_path)
        with FlextInfraTestRunner.nodes.raises(
            AssertionError, match="^Expected non-file: "
        ):
            u.Cli.files_assert_exists(path, options=directory)
        with FlextInfraTestRunner.nodes.raises(
            AssertionError, match="^Expected file: "
        ):
            u.Cli.files_assert_exists(tmp_path, options=regular)

    @staticmethod
    def test_directory_assertions_work_without_a_file_predicate(tmp_path: Path) -> None:
        """Leave the file check unselected for both directory expectations."""
        path = tmp_path / "record.txt"
        path.touch()
        required = m.Cli.FileAssertionOptions(is_dir=True)
        forbidden = m.Cli.FileAssertionOptions(is_dir=False)

        with FlextInfraTestRunner.nodes.raises(
            AssertionError, match="^Expected directory: "
        ):
            u.Cli.files_assert_exists(path, options=required)
        with FlextInfraTestRunner.nodes.raises(
            AssertionError, match="^Expected non-directory: "
        ):
            u.Cli.files_assert_exists(tmp_path, options=forbidden)

    @staticmethod
    def test_ensure_dir_creates_nested_directories(tmp_path: Path) -> None:
        """Verify that ensure dir creates nested directories."""
        target = tmp_path / "new" / "subdir"
        tm.ok(u.Cli.ensure_dir(target))
        tm.ok(target.is_dir())
