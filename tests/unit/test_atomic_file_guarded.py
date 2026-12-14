"""Public complete-state precondition contract for atomic text publication.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

import flext_infra
import pytest

import tests

if TYPE_CHECKING:
    from tests import p


class TestsFlextCliAtomicFileGuarded:
    """Observable guarded-write behavior through public Flext CLI surfaces."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    @pytest.mark.parametrize("scenario", ["unlink-failure", "competing-creation"])
    def test_audit_boundary_preserves_publication_contract(
        tmp_path: Path, scenario: str
    ) -> None:
        """Retain native failure, competing bytes and authenticated stage cleanup.

        The consumer imports the ``tests`` facade tier (0d1c3e24), so it runs as
        the ``tests.fixtures.atomic_guarded_consumer`` module from the project
        root, as ``tests.fixtures.dag_report`` does; ``-E`` keeps ``PYTHON*``
        variables out of the fresh interpreter.
        """
        project = Path(__file__).resolve().parents[2]
        outcome = tests.tm.ok(
            tests.u.Cli.run(
                (
                    sys.executable,
                    "-E",
                    "-m",
                    "tests.fixtures.atomic_guarded_consumer",
                    str(tmp_path),
                    scenario,
                ),
                tests.m.Cli.RunRequest(cwd=project, check=False),
            ),
        )
        tests.tm.that(
            tests.u.Cli.process_succeeded(outcome.outcome), eq=True, msg=outcome.stderr
        )
        tests.tm.that(outcome.stderr, eq="")

    def test_matching_content_is_replaced(self, tmp_path: Path) -> None:
        """Publish when the complete physical version matches."""
        path = tmp_path / "atomic.txt"
        path.write_text("before", encoding="utf-8")
        before = self._snapshot(path, required=True)

        result = tests.u.Cli.atomic_write_text_file_guarded(before, "after")

        tests.tm.ok(result)
        tests.tm.that(path.read_text(encoding="utf-8"), eq="after")

    def test_empty_content_differs_from_absence(self, tmp_path: Path) -> None:
        """Treat empty bytes as an existing version rather than an absence marker."""
        path = tmp_path / "atomic.txt"
        path.write_bytes(b"")
        before = self._snapshot(path, required=True)

        result = tests.u.Cli.atomic_write_text_file_guarded(before, "after")

        tests.tm.ok(result)
        tests.tm.that(path.read_text(encoding="utf-8"), eq="after")

    def test_crlf_precondition_compares_raw_bytes(self, tmp_path: Path) -> None:
        """Keep platform newline translation outside the version contract."""
        path = tmp_path / "atomic.txt"
        path.write_bytes(b"before\r\n")
        before = self._snapshot(path, required=True)

        result = tests.u.Cli.atomic_write_text_file_guarded(before, "after\n")

        tests.tm.ok(result)
        tests.tm.that(path.read_bytes(), eq=b"after\n")

    def test_stale_content_is_preserved(self, tmp_path: Path) -> None:
        """Preserve a destination changed after the caller formed its plan."""
        path = tmp_path / "atomic.txt"
        path.write_text("planned", encoding="utf-8")
        before = self._snapshot(path, required=True)
        path.write_text("concurrent", encoding="utf-8")

        result = tests.u.Cli.atomic_write_text_file_guarded(before, "replacement")

        tests.tm.fail(result)
        tests.tm.that(path.read_text(encoding="utf-8"), eq="concurrent")

    def test_none_creates_only_an_absent_destination(self, tmp_path: Path) -> None:
        """Create only when the complete planned state records absence."""
        path = tmp_path / "atomic.txt"
        before = self._snapshot(path)

        result = tests.u.Cli.atomic_write_text_file_guarded(before, "created")

        tests.tm.ok(result)
        tests.tm.that(path.read_text(encoding="utf-8"), eq="created")

    def test_none_rejects_an_existing_destination(self, tmp_path: Path) -> None:
        """Do not overwrite a file that appeared after an absence plan."""
        path = tmp_path / "atomic.txt"
        before = self._snapshot(path)
        path.write_text("concurrent", encoding="utf-8")

        result = tests.u.Cli.atomic_write_text_file_guarded(before, "replacement")

        tests.tm.fail(result)
        tests.tm.that(path.read_text(encoding="utf-8"), eq="concurrent")

    def test_expected_file_must_still_exist(self, tmp_path: Path) -> None:
        """Do not recreate a file removed after planning."""
        path = tmp_path / "atomic.txt"
        path.write_text("planned", encoding="utf-8")
        before = self._snapshot(path, required=True)
        path.unlink()

        result = tests.u.Cli.atomic_write_text_file_guarded(before, "replacement")

        tests.tm.fail(result)
        tests.tm.fail(path.exists())

    def test_missing_parent_is_not_created(self, tmp_path: Path) -> None:
        """Leave no partial directory tree for a guarded-write failure."""
        parent = tmp_path / "missing"
        parent.mkdir()
        path = parent / "atomic.txt"
        before = self._snapshot(path)
        parent.rmdir()

        result = tests.u.Cli.atomic_write_text_file_guarded(before, "replacement")

        tests.tm.fail(result)
        tests.tm.fail(parent.exists())

    def test_absent_snapshot_rejects_replaced_parent(self, tmp_path: Path) -> None:
        """Never create a file under a new parent that reused the planned path."""
        parent = tmp_path / "parent"
        parent.mkdir()
        path = parent / "atomic.txt"
        before = self._snapshot(path)
        original = tmp_path / "original-parent"
        parent.rename(original)
        parent.mkdir()

        result = tests.u.Cli.atomic_write_text_file_guarded(before, "replacement")

        tests.tm.fail(result)
        tests.tm.fail(path.exists())
        tests.tm.fail((original / path.name).exists())

    def test_aliased_parent_is_rejected(self, tmp_path: Path) -> None:
        """Do not publish through a parent directory alias."""
        linked_parent = tmp_path / "linked"
        linked_parent.mkdir()
        target = linked_parent / "atomic.txt"
        target.write_text("before", encoding="utf-8")
        before = self._snapshot(target, required=True)
        owner = tmp_path / "owner"
        linked_parent.rename(owner)
        linked_parent.symlink_to(owner, target_is_directory=True)

        result = tests.u.Cli.atomic_write_text_file_guarded(before, "after")

        tests.tm.fail(result)
        tests.tm.that((owner / "atomic.txt").read_text(encoding="utf-8"), eq="before")

    def test_symlinked_ancestor_is_rejected(self, tmp_path: Path) -> None:
        """An ancestor above the parent that became an alias blocks publication."""
        ancestor = tmp_path / "ancestor"
        target = ancestor / "nested" / "atomic.txt"
        target.parent.mkdir(parents=True)
        target.write_text("before", encoding="utf-8")
        before = self._snapshot(target, required=True)
        owner = tmp_path / "owner"
        ancestor.rename(owner)
        ancestor.symlink_to(owner, target_is_directory=True)

        result = tests.u.Cli.atomic_write_text_file_guarded(before, "after")

        tests.tm.fail(result, has="not a real directory")
        tests.tm.that(
            (owner / "nested" / "atomic.txt").read_text(encoding="utf-8"),
            eq="before",
        )

    def test_replaced_ancestor_is_rejected(self, tmp_path: Path) -> None:
        """A same-named ancestor recreated above the parent blocks publication."""
        ancestor = tmp_path / "ancestor"
        target = ancestor / "nested" / "atomic.txt"
        target.parent.mkdir(parents=True)
        target.write_text("before", encoding="utf-8")
        before = self._snapshot(target, required=True)
        original = tmp_path / "original"
        ancestor.rename(original)
        target.parent.mkdir(parents=True)
        target.write_text("before", encoding="utf-8")

        result = tests.u.Cli.atomic_write_text_file_guarded(before, "after")

        tests.tm.fail(result)
        tests.tm.that(target.read_text(encoding="utf-8"), eq="before")
        tests.tm.that(
            (original / "nested" / "atomic.txt").read_text(encoding="utf-8"),
            eq="before",
        )

    @staticmethod
    def _snapshot(path: Path, *, required: bool = False) -> p.Cli.AtomicFileState:
        result = tests.u.Cli.atomic_read_binary_file_state(path, required=required)
        tests.tm.ok(result)
        return result.value
