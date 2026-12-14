"""Physical identity contract for guarded empty-directory operations.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import stat
from pathlib import Path

import flext_infra
import pytest

import tests


class TestsFlextCliAtomicDirectoryIdentity:
    """Prove directory effects consume exact parent and leaf identities."""

    @staticmethod
    def test_snapshot_distinguishes_absence_from_empty_directory(
        tmp_path: Path,
    ) -> None:
        """Return parent identity for absence and complete identity for presence."""
        target = tmp_path / "state"
        absent = tests.u.atomic_directory_snapshot(target)
        parent_state = tmp_path.lstat()
        tests.tm.fail(absent.exists)
        tests.tm.that(absent.parent_device, eq=parent_state.st_dev)
        tests.tm.that(absent.parent_inode, eq=parent_state.st_ino)

        target.mkdir()
        present = tests.u.atomic_directory_snapshot(target, required=True)
        host_state = target.lstat()
        tests.tm.ok(present.exists)
        tests.tm.that(present.mode, eq=stat.S_IMODE(host_state.st_mode))
        tests.tm.that(present.device, eq=host_state.st_dev)
        tests.tm.that(present.inode, eq=host_state.st_ino)
        tests.tm.that(present.link_count, eq=host_state.st_nlink)

    @staticmethod
    def test_required_snapshot_rejects_absence(tmp_path: Path) -> None:
        """Fail rather than manufacturing an existing directory identity."""
        result = tests.u.Cli.atomic_read_empty_directory_state(
            tmp_path / "missing",
            required=True,
        )

        tests.tm.fail(result)

    @staticmethod
    def test_create_materializes_exact_mode_and_returns_inode(
        tmp_path: Path,
    ) -> None:
        """Create from exact absence and report the materialized physical state."""
        target = tmp_path / "created"
        before = tests.u.atomic_directory_snapshot(target)

        result = tests.u.Cli.atomic_create_empty_directory_guarded(
            before,
            permission_mode=0o750,
        )

        tests.tm.ok(result)
        host_state = target.lstat()
        tests.tm.that(stat.S_IMODE(host_state.st_mode), eq=0o750)
        tests.tm.that(result.value.inode, eq=host_state.st_ino)
        tests.tm.that(tuple(target.iterdir()), eq=())

    @staticmethod
    def test_create_rejects_replaced_parent(tmp_path: Path) -> None:
        """Never apply an absent snapshot to a new directory at the same path."""
        parent = tmp_path / "parent"
        parent.mkdir()
        target = parent / "created"
        before = tests.u.atomic_directory_snapshot(target)
        original_parent = tmp_path / "original-parent"
        parent.rename(original_parent)
        parent.mkdir()

        result = tests.u.Cli.atomic_create_empty_directory_guarded(
            before,
            permission_mode=0o700,
        )

        tests.tm.fail(result)
        tests.tm.fail(target.exists())
        tests.tm.fail((original_parent / target.name).exists())

    @staticmethod
    def test_delete_rejects_replacement_inode_with_same_mode(
        tmp_path: Path,
    ) -> None:
        """Do not remove a new empty inode that merely matches visible mode."""
        target = tmp_path / "empty"
        target.mkdir(mode=0o750)
        before = tests.u.atomic_directory_snapshot(target, required=True)
        old = tmp_path / "old"
        target.rename(old)
        target.mkdir()
        target.chmod(
            tests.tm.not_none(
                before.mode, msg="required directory snapshot unexpectedly absent"
            ),
        )

        result = tests.u.Cli.atomic_delete_empty_directory_guarded(before)

        tests.tm.fail(result)
        tests.tm.ok(target.is_dir())
        tests.tm.ok(old.is_dir())

    @staticmethod
    def test_scratch_delete_removes_the_directory_without_durability(
        tmp_path: Path,
    ) -> None:
        """A scratch rmdir keeps the CAS contract and only skips the parent fsync."""
        target = tmp_path / "scratch"
        target.mkdir(mode=0o750)
        before = tests.u.atomic_directory_snapshot(target, required=True)

        result = tests.u.Cli.atomic_delete_empty_directory_guarded(
            before, durable=False
        )

        tests.tm.ok(result)
        tests.tm.fail(target.exists())

    @staticmethod
    @pytest.mark.parametrize("entry_kind", ["file", "directory"])
    def test_late_content_prevents_delete(
        tmp_path: Path,
        entry_kind: str,
    ) -> None:
        """Preserve regular or directory content added after the empty snapshot."""
        target = tmp_path / f"empty-{entry_kind}"
        target.mkdir()
        before = tests.u.atomic_directory_snapshot(target, required=True)
        child = target / "late"
        if entry_kind == "file":
            child.write_bytes(b"content")
        else:
            child.mkdir()

        result = tests.u.Cli.atomic_delete_empty_directory_guarded(before)

        tests.tm.fail(result)
        tests.tm.ok(target.is_dir())
        tests.tm.ok(child.exists())

    @staticmethod
    def test_leaf_symlink_is_never_a_directory_state(tmp_path: Path) -> None:
        """Reject a final-entry alias without touching its physical target."""
        physical = tmp_path / "physical"
        physical.mkdir()
        alias = tmp_path / "alias"
        alias.symlink_to(physical, target_is_directory=True)

        result = tests.u.Cli.atomic_read_empty_directory_state(alias, required=True)

        tests.tm.fail(result)
        tests.tm.ok(physical.is_dir())
        tests.tm.ok(alias.is_symlink())

    @staticmethod
    def test_ancestor_symlink_is_never_traversed(tmp_path: Path) -> None:
        """Reject aliases in every ancestor, not only the final parent entry."""
        physical = tmp_path / "physical"
        physical.mkdir()
        (physical / "empty").mkdir()
        alias = tmp_path / "alias"
        alias.symlink_to(physical, target_is_directory=True)

        result = tests.u.Cli.atomic_read_empty_directory_state(
            alias / "empty", required=True
        )

        tests.tm.fail(result)
        tests.tm.ok((physical / "empty").is_dir())

    @staticmethod
    def test_state_model_rejects_reparse_identity(tmp_path: Path) -> None:
        """Keep a nonzero host reparse tag outside the public CAS contract."""
        parent_state = tmp_path.lstat()
        with flext_infra.FlextInfraTestRunner.nodes.raises(tests.m.ValidationError):
            tests.m.Cli.AtomicDirectoryState(
                path=tmp_path / "reparse",
                exists=True,
                parent_device=parent_state.st_dev,
                parent_inode=parent_state.st_ino,
                mode=0o700,
                device=parent_state.st_dev,
                inode=parent_state.st_ino,
                link_count=1,
                reparse_tag=1,
            )
