"""Physical identity contract for guarded empty-directory operations.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import stat
from pathlib import Path

import pytest
from flext_infra import FlextInfraTestRunner

from tests import m, tm, u


class TestsFlextCliAtomicDirectoryIdentity:
    """Prove directory effects consume exact parent and leaf identities."""

    @staticmethod
    def test_snapshot_distinguishes_absence_from_empty_directory(
        tmp_path: Path,
    ) -> None:
        """Return parent identity for absence and complete identity for presence."""
        target = tmp_path / "state"
        absent = u.atomic_directory_snapshot(target)
        parent_state = tmp_path.lstat()
        tm.fail(absent.exists)
        tm.that(absent.parent_device, eq=parent_state.st_dev)
        tm.that(absent.parent_inode, eq=parent_state.st_ino)

        target.mkdir()
        present = u.atomic_directory_snapshot(target, required=True)
        host_state = target.lstat()
        tm.ok(present.exists)
        tm.that(present.mode, eq=stat.S_IMODE(host_state.st_mode))
        tm.that(present.device, eq=host_state.st_dev)
        tm.that(present.inode, eq=host_state.st_ino)
        tm.that(present.link_count, eq=host_state.st_nlink)

    @staticmethod
    def test_required_snapshot_rejects_absence(tmp_path: Path) -> None:
        """Fail rather than manufacturing an existing directory identity."""
        result = u.Cli.atomic_read_empty_directory_state(
            tmp_path / "missing",
            required=True,
        )

        tm.fail(result)

    @staticmethod
    def test_create_materializes_exact_mode_and_returns_inode(
        tmp_path: Path,
    ) -> None:
        """Create from exact absence and report the materialized physical state."""
        target = tmp_path / "created"
        before = u.atomic_directory_snapshot(target)

        result = u.Cli.atomic_create_empty_directory_guarded(
            before,
            permission_mode=0o750,
        )

        tm.ok(result)
        host_state = target.lstat()
        tm.that(stat.S_IMODE(host_state.st_mode), eq=0o750)
        tm.that(result.value.inode, eq=host_state.st_ino)
        tm.that(tuple(target.iterdir()), eq=())

    @staticmethod
    def test_create_rejects_replaced_parent(tmp_path: Path) -> None:
        """Never apply an absent snapshot to a new directory at the same path."""
        parent = tmp_path / "parent"
        parent.mkdir()
        target = parent / "created"
        before = u.atomic_directory_snapshot(target)
        original_parent = tmp_path / "original-parent"
        parent.rename(original_parent)
        parent.mkdir()

        result = u.Cli.atomic_create_empty_directory_guarded(
            before,
            permission_mode=0o700,
        )

        tm.fail(result)
        tm.fail(target.exists())
        tm.fail((original_parent / target.name).exists())

    @staticmethod
    def test_delete_rejects_replacement_inode_with_same_mode(
        tmp_path: Path,
    ) -> None:
        """Do not remove a new empty inode that merely matches visible mode."""
        target = tmp_path / "empty"
        target.mkdir(mode=0o750)
        before = u.atomic_directory_snapshot(target, required=True)
        old = tmp_path / "old"
        target.rename(old)
        target.mkdir()
        target.chmod(
            tm.not_none(
                before.mode, msg="required directory snapshot unexpectedly absent"
            ),
        )

        result = u.Cli.atomic_delete_empty_directory_guarded(before)

        tm.fail(result)
        tm.ok(target.is_dir())
        tm.ok(old.is_dir())

    @staticmethod
    def test_scratch_delete_removes_the_directory_without_durability(
        tmp_path: Path,
    ) -> None:
        """A scratch rmdir keeps the CAS contract and only skips the parent fsync."""
        target = tmp_path / "scratch"
        target.mkdir(mode=0o750)
        before = u.atomic_directory_snapshot(target, required=True)

        result = u.Cli.atomic_delete_empty_directory_guarded(before, durable=False)

        tm.ok(result)
        tm.fail(target.exists())

    @staticmethod
    @pytest.mark.parametrize("operation", ["rename_entry_noreplace"])
    def test_marked_rename_warns_and_never_replaces_an_entry(
        tmp_path: Path, operation: str
    ) -> None:
        """The marked signature names its replacement and keeps the inode it moves."""
        source, occupied, target = (
            tmp_path / name for name in ("source", "occupied", "target")
        )
        source.mkdir()
        occupied.mkdir()
        inode = source.stat().st_ino
        rename = getattr(u.Cli, operation)
        warning = rf"^compat: u\.Cli\.{operation} "

        with (
            u.Cli.parent_descriptor(source) as parent,
            pytest.warns(DeprecationWarning, match=warning),
            FlextInfraTestRunner.nodes.raises(FileExistsError),
        ):
            rename(parent, source, parent, occupied)
        tm.that(source.stat().st_ino, eq=inode)

        with (
            u.Cli.parent_descriptor(source) as parent,
            pytest.warns(DeprecationWarning, match=warning),
        ):
            rename(parent, source, parent, target)
        tm.fail(source.exists())
        tm.that(target.stat().st_ino, eq=inode)

    @staticmethod
    @pytest.mark.parametrize("operation", ["rename_entry_noreplace"])
    def test_marked_rename_refuses_an_entry_outside_its_opened_parent(
        tmp_path: Path, operation: str
    ) -> None:
        """A same-named entry of the opened parent never moves in its place."""
        opened, foreign, target = (
            tmp_path / "opened" / "entry",
            tmp_path / "foreign" / "entry",
            tmp_path / "opened" / "target",
        )
        opened.mkdir(parents=True)
        foreign.mkdir(parents=True)
        inodes = (opened.stat().st_ino, foreign.stat().st_ino)

        with (
            u.Cli.parent_descriptor(opened) as parent,
            pytest.warns(DeprecationWarning, match=rf"^compat: u\.Cli\.{operation} "),
            FlextInfraTestRunner.nodes.raises(OSError, match="authenticated parent"),
        ):
            getattr(u.Cli, operation)(parent, foreign, parent, target)

        tm.that((opened.stat().st_ino, foreign.stat().st_ino), eq=inodes)
        tm.fail(target.exists())

    @staticmethod
    @pytest.mark.parametrize("entry_kind", ["file", "directory"])
    def test_late_content_prevents_delete(
        tmp_path: Path,
        entry_kind: str,
    ) -> None:
        """Preserve regular or directory content added after the empty snapshot."""
        target = tmp_path / f"empty-{entry_kind}"
        target.mkdir()
        before = u.atomic_directory_snapshot(target, required=True)
        child = target / "late"
        if entry_kind == "file":
            child.write_bytes(b"content")
        else:
            child.mkdir()

        result = u.Cli.atomic_delete_empty_directory_guarded(before)

        tm.fail(result)
        tm.ok(target.is_dir())
        tm.ok(child.exists())

    @staticmethod
    def test_leaf_symlink_is_never_a_directory_state(tmp_path: Path) -> None:
        """Reject a final-entry alias without touching its physical target."""
        physical = tmp_path / "physical"
        physical.mkdir()
        alias = tmp_path / "alias"
        alias.symlink_to(physical, target_is_directory=True)

        result = u.Cli.atomic_read_empty_directory_state(alias, required=True)

        tm.fail(result)
        tm.ok(physical.is_dir())
        tm.ok(alias.is_symlink())

    @staticmethod
    def test_ancestor_symlink_is_never_traversed(tmp_path: Path) -> None:
        """Reject aliases in every ancestor, not only the final parent entry."""
        physical = tmp_path / "physical"
        physical.mkdir()
        (physical / "empty").mkdir()
        alias = tmp_path / "alias"
        alias.symlink_to(physical, target_is_directory=True)

        result = u.Cli.atomic_read_empty_directory_state(alias / "empty", required=True)

        tm.fail(result)
        tm.ok((physical / "empty").is_dir())

    @staticmethod
    def test_state_model_rejects_reparse_identity(tmp_path: Path) -> None:
        """Keep a nonzero host reparse tag outside the public CAS contract."""
        parent_state = tmp_path.lstat()
        with FlextInfraTestRunner.nodes.raises(m.ValidationError):
            m.Cli.AtomicDirectoryState(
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
