"""Behavioral tests for filesystem helpers exposed via ``cli`` and ``u.Cli``.

Exercises the public file-IO contract (text/json round-trips, typed JSON model
reads, file copy/delete, directory creation, and Git-aware file matching)
through the published ``cli`` service functions and ``u.Cli`` utility surface.
Every assertion checks observable behavior: returned values, the ``r[T]``
success/failure outcome, and on-disk state read back through the public API.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

import flext_cli
import tests
from tests import c, t

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliFilesCov:
    """Public file-IO contract of ``cli`` file helpers and ``u.Cli``."""

    @staticmethod
    def test_write_then_read_text_round_trips_content(tmp_path: Path) -> None:
        """Verify that write then read text round trips content."""
        path = tmp_path / "test.txt"
        tests.tm.ok(tests.u.Cli.files_write_text(path, "hello world"))
        read_result = tests.u.Cli.files_read_text(path)
        tests.tm.ok(read_result, eq="hello world")

    @staticmethod
    def test_read_text_fails_for_missing_file(tmp_path: Path) -> None:
        """Verify that read text fails for missing file."""
        tests.tm.fail(tests.u.Cli.files_read_text(tmp_path / "missing.txt"))

    @staticmethod
    def test_write_text_fails_for_unwritable_path(tmp_path: Path) -> None:
        """Verify that write text fails for unwritable path.

        The parent crosses a regular file, so the write fails for any user,
        root included, and nothing is written outside ``tmp_path``.
        """
        blocker = tmp_path / "blocker"
        blocker.write_text("not a directory", encoding="utf-8")
        tests.tm.fail(tests.u.Cli.files_write_text(blocker / "x" / "file.txt", "x"))

    @staticmethod
    def test_write_then_read_json_round_trips(tmp_path: Path) -> None:
        """Verify that write then read json round trips."""
        path = tmp_path / "data.json"
        tests.tm.ok(flext_cli.cli.write_json_file(path, {"key": "value"}))
        read_result = flext_cli.cli.read_json_file(path)
        tests.tm.ok(read_result, eq={"key": "value"})

    @staticmethod
    def test_read_json_fails_for_missing_file(tmp_path: Path) -> None:
        """Verify that read json fails for missing file."""
        tests.tm.fail(flext_cli.cli.read_json_file(tmp_path / "missing.json"))

    @staticmethod
    def test_read_json_model_parses_into_typed_model(tmp_path: Path) -> None:
        """Verify that read json model parses into typed model."""
        path = tmp_path / "opts.json"
        path.write_text('{"indent": 4, "sort_keys": true}', encoding="utf-8")
        result = flext_cli.cli.read_json_model(path, tests.m.Cli.JsonWriteOptions)
        tests.tm.ok(result)
        tests.tm.that(result.value.indent, eq=4)
        tests.tm.ok(result.value.sort_keys)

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
        result = flext_cli.cli.read_json_model(path, tests.m.Tests.YamlService)
        tests.tm.that(result.success, eq=valid)
        if valid:
            tests.tm.that(
                result.value, eq=tests.m.Tests.YamlService.model_validate_json(content)
            )
        else:
            tests.tm.that(result.exception, is_=tests.m.ValidationError)
            with tests.u.Tests.raises(tests.m.ValidationError) as raised:
                _ = result.value
            tests.tm.ok(raised.value is result.exception)

    @staticmethod
    def test_read_json_model_retains_missing_file_cause(tmp_path: Path) -> None:
        """A typed JSON read retains the native filesystem failure and cause."""
        path = tmp_path / "missing.json"
        result = flext_cli.cli.read_json_model(path, tests.m.Tests.YamlService)
        tests.tm.fail(result)
        exception = result.exception
        tests.tm.that(exception, is_=FileNotFoundError)
        if isinstance(exception, FileNotFoundError):
            tests.tm.that(exception.filename, eq=str(path))
        with tests.u.Tests.raises(FileNotFoundError) as raised:
            _ = result.value
        tests.tm.ok(raised.value is exception)

    @staticmethod
    @c.Tests.MARK.parametrize("line_break", ["\n", "\r\n"], ids=["lf", "crlf"])
    def test_csv_round_trip_preserves_multiline_cells(line_break: str) -> None:
        """Preserve embedded line endings through the public CSV contract."""
        rows = [["name", "value"], ["item", f"first{line_break}second"]]

        tests.tm.ok(tests.u.Cli.csv_loads(tests.u.Cli.csv_dumps(rows)), eq=rows)

    @staticmethod
    def test_copy_file_duplicates_content_to_destination(tmp_path: Path) -> None:
        """Verify that copy file duplicates content to destination."""
        src = tmp_path / "src.txt"
        dst = tmp_path / "dst.txt"
        src.write_text("content", encoding="utf-8")
        tests.tm.ok(flext_cli.cli.copy_file(src, dst))
        tests.tm.that(dst.read_text(encoding="utf-8"), eq="content")

    @staticmethod
    def test_delete_removes_existing_file(tmp_path: Path) -> None:
        """Verify that delete removes existing file."""
        path = tmp_path / "to_delete.txt"
        path.write_text("bye", encoding="utf-8")
        tests.tm.ok(tests.u.Cli.files_delete(path))
        tests.tm.fail(path.exists())

    @staticmethod
    def test_delete_is_idempotent_for_missing_file(tmp_path: Path) -> None:
        """Verify that delete is idempotent for missing file."""
        tests.tm.ok(tests.u.Cli.files_delete(tmp_path / "missing.txt"))

    @staticmethod
    def test_file_assertions_check_the_file_predicate_first(tmp_path: Path) -> None:
        """Preserve the first failure when both requested properties disagree."""
        path = tmp_path / "record.txt"
        path.touch()
        regular = tests.m.Cli.FileAssertionOptions(is_file=True, is_dir=False)
        directory = tests.m.Cli.FileAssertionOptions(is_file=False, is_dir=True)

        tests.tm.that(tests.u.Cli.files_assert_exists(path, options=regular), eq=path)
        tests.tm.that(
            tests.u.Cli.files_assert_exists(tmp_path, options=directory), eq=tmp_path
        )
        with tests.u.Tests.raises(AssertionError, match="^Expected non-file: "):
            tests.u.Cli.files_assert_exists(path, options=directory)
        with tests.u.Tests.raises(AssertionError, match="^Expected file: "):
            tests.u.Cli.files_assert_exists(tmp_path, options=regular)

    @staticmethod
    def test_directory_assertions_work_without_a_file_predicate(tmp_path: Path) -> None:
        """Leave the file check unselected for both directory expectations."""
        path = tmp_path / "record.txt"
        path.touch()
        required = tests.m.Cli.FileAssertionOptions(is_dir=True)
        forbidden = tests.m.Cli.FileAssertionOptions(is_dir=False)

        with tests.u.Tests.raises(AssertionError, match="^Expected directory: "):
            tests.u.Cli.files_assert_exists(path, options=required)
        with tests.u.Tests.raises(AssertionError, match="^Expected non-directory: "):
            tests.u.Cli.files_assert_exists(tmp_path, options=forbidden)

    @staticmethod
    def test_ensure_dir_creates_nested_directories(tmp_path: Path) -> None:
        """Verify that ensure dir creates nested directories."""
        target = tmp_path / "new" / "subdir"
        tests.tm.ok(tests.u.Cli.ensure_dir(target))
        tests.tm.ok(target.is_dir())

    @staticmethod
    @pytest.mark.parametrize("inside_git", [True, False], ids=["git", "plain"])
    def test_files_matching_selects_visible_files_by_pattern(
        tmp_path: Path,
        monkeypatch: t.Tests.MonkeyPatch,
        *,
        inside_git: bool,
    ) -> None:
        """Git-ignored files are never selected; patterns filter the rest."""
        # The redirected make-test TMPDIR can sit inside the superproject
        # worktree; ceiling the discovery at the case root so the plain case
        # exercises the documented outside-a-worktree path.
        monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
        for name in c.Cli.GIT_REPOSITORY_ENV_KEYS:
            monkeypatch.delenv(name, raising=False)
        if inside_git:
            tests.tm.ok(
                tests.u.Cli.run(
                    ["git", "init", "--quiet"],
                    tests.m.Cli.RunRequest(
                        cwd=tmp_path, check=False, output=c.Cli.ProcessOutputMode.BYTES
                    ),
                )
            )
        for relative in ("pkg/mod.py", "pkg/notes.txt", "build/gen.py", "tests/t.py"):
            tests.tm.ok(tests.u.Cli.ensure_dir((tmp_path / relative).parent))
            tests.tm.ok(tests.u.Cli.files_write_text(tmp_path / relative, ""))
        tests.tm.ok(tests.u.Cli.files_write_text(tmp_path / ".gitignore", "build/\n"))

        result = tests.u.Cli.files_matching(
            tmp_path, includes=["*.py"], excludes=["tests/*"]
        )

        tests.tm.ok(result)
        visible = ["pkg/mod.py"] if inside_git else ["build/gen.py", "pkg/mod.py"]
        tests.tm.that(
            [path.relative_to(tmp_path.resolve()).as_posix() for path in result.value],
            eq=visible,
        )

    @staticmethod
    def test_files_matching_root_ignores_a_foreign_repository(
        tmp_path: Path,
        monkeypatch: t.Tests.MonkeyPatch,
    ) -> None:
        """A foreign GIT_DIR cannot redirect a root-scoped selection."""
        foreign = tmp_path / "foreign"
        tests.tm.ok(tests.u.Cli.ensure_dir(foreign))
        tests.tm.ok(
            tests.u.Cli.run(
                ["git", "init", "--quiet"],
                tests.m.Cli.RunRequest(
                    cwd=foreign, check=False, output=c.Cli.ProcessOutputMode.BYTES
                ),
            )
        )
        tests.tm.ok(tests.u.Cli.files_write_text(foreign / "only.py", ""))
        root = tmp_path / "root"
        tests.tm.ok(tests.u.Cli.ensure_dir(root / "pkg"))
        tests.tm.ok(tests.u.Cli.files_write_text(root / "pkg" / "mod.py", ""))
        monkeypatch.setenv("GIT_DIR", str(foreign / ".git"))
        monkeypatch.setenv("GIT_WORK_TREE", str(foreign))
        monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(root.parent))

        result = tests.u.Cli.files_matching(root, includes=["*.py"])

        tests.tm.ok(result)
        tests.tm.that(
            [path.relative_to(root.resolve()).as_posix() for path in result.value],
            eq=["pkg/mod.py"],
        )

    @staticmethod
    def test_files_matching_fails_for_missing_root(tmp_path: Path) -> None:
        """A root that is not a directory fails instead of selecting nothing."""
        tests.tm.fail(
            tests.u.Cli.files_matching(tmp_path / "missing", includes=["*.py"])
        )
