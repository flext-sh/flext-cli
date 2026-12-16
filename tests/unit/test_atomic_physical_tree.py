"""Hostile public contracts for physical-tree inventory and guarded cleanup.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import TYPE_CHECKING

import flext_infra
import pytest

import tests

if TYPE_CHECKING:
    from tests import p


class TestsFlextCliAtomicPhysicalTree:
    """Prove manifests authenticate every entry before nonrecursive cleanup."""

    @staticmethod
    def test_file_snapshot_and_tree_digest_share_exact_large_input(
        tmp_path: Path,
    ) -> None:
        """Byte snapshots and incremental inventory agree beyond one read chunk."""
        root = tmp_path / "tree"
        root.mkdir()
        path = root / "payload.bin"
        payload = bytes(range(256)) * 16_385
        path.write_bytes(payload)
        manifest = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_tree(root))
        snapshot = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_state(path, required=True)
        )
        tests.tm.that(snapshot.content, eq=payload)
        tests.tm.that(len(manifest.entries), eq=1)
        entry = manifest.entries[0]
        tests.tm.that(entry.path, eq=path)
        tests.tm.that(entry.size, eq=len(payload))
        tests.tm.that(entry.sha256, eq=tests.u.Cli.sha256_bytes(payload))
        tests.tm.that((entry.device, entry.inode), eq=(snapshot.device, snapshot.inode))

    @staticmethod
    def test_reference_inventory_equals_a_full_inventory_of_an_unchanged_tree(
        tmp_path: Path,
    ) -> None:
        """A proven manifest yields the exact manifest a full read produces."""
        root = tmp_path / "tree"
        (root / "nested").mkdir(parents=True)
        (root / "a.bin").write_bytes(b"alpha")
        (root / "nested" / "b.bin").write_bytes(b"beta")
        proven = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_tree(root))

        reused = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_tree(root, proven))

        tests.tm.that(
            reused, eq=tests.tm.ok(tests.u.Cli.atomic_inventory_physical_tree(root))
        )

    @staticmethod
    def test_reference_from_a_renamed_root_rebases_onto_the_new_root(
        tmp_path: Path,
    ) -> None:
        """A reference proven under another root path rebases every entry exactly."""
        before = tmp_path / "before"
        (before / "nested" / "deep").mkdir(parents=True)
        (before / "a.bin").write_bytes(b"alpha")
        (before / "nested" / "deep" / "b.bin").write_bytes(b"beta")
        proven = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_tree(before))
        after = tmp_path / "after"
        before.rename(after)

        reused = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_tree(after, proven))

        tests.tm.that(
            reused, eq=tests.tm.ok(tests.u.Cli.atomic_inventory_physical_tree(after))
        )
        tests.tm.that(
            tuple(entry.path for entry in reused.entries),
            eq=tuple(
                after / entry.path.relative_to(before) for entry in proven.entries
            ),
        )

    @staticmethod
    def test_a_sibling_sharing_the_root_name_prefix_is_outside_the_root(
        tmp_path: Path,
    ) -> None:
        """``tree-sibling`` starts with ``tree`` yet is never inside ``tree``."""
        root = tmp_path / "tree"
        root.mkdir()
        (root / "payload.txt").write_text("payload", encoding="utf-8")
        manifest = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_tree(root))
        forged = manifest.entries[0].model_copy(
            update={"path": tmp_path / "tree-sibling" / "payload.txt"},
        )

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            tests.m.ValidationError, match="outside its root"
        ):
            tests.m.Cli.AtomicPhysicalTreeManifest(
                root=manifest.root, entries=(forged,)
            )

    @staticmethod
    def test_reference_inventory_rereads_a_file_whose_version_identity_differs(
        tmp_path: Path,
    ) -> None:
        """Equal size and mtime never prove content; a version change is read."""
        root = tmp_path / "tree"
        root.mkdir()
        payload = root / "payload.bin"
        payload.write_bytes(b"before")
        proven = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_tree(root))
        prior = proven.entries[0]
        payload.write_bytes(b"after!")
        os.utime(payload, ns=(prior.mtime_ns, prior.mtime_ns))
        # The reference records an older version (ctime) of the same inode.
        reference = proven.model_copy(
            update={
                "entries": (prior.model_copy(update={"ctime_ns": prior.ctime_ns - 1}),),
            },
        )

        observed = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_tree(root, reference)
        )

        entry = observed.entries[0]
        tests.tm.that((entry.size, entry.mtime_ns), eq=(prior.size, prior.mtime_ns))
        tests.tm.that(entry.sha256, eq=tests.u.Cli.sha256_bytes(b"after!"))

    def test_inventory_preserves_mount_identity_across_entries_and_reads(
        self,
        tmp_path: Path,
    ) -> None:
        """Native mount identity is stable for a directory and its regular file."""
        root = tmp_path / "tree"
        root.mkdir()
        payload = root / "payload"
        payload.write_bytes(b"payload")

        first = self._inventory(root)
        second = self._inventory(root)

        tests.tm.ok(first.root.mount_id > 0)
        tests.tm.that(second.root.mount_id, eq=first.root.mount_id)
        tests.tm.that(first.entries[0].mount_id, eq=first.root.mount_id)
        tests.tm.that(second.entries[0].mount_id, eq=first.entries[0].mount_id)
        tests.tm.ok(tests.u.Cli.atomic_cleanup_physical_tree_guarded(second))
        tests.tm.fail(root.exists())

    @staticmethod
    def test_inventory_records_ordered_parent_bound_physical_state(
        tmp_path: Path,
    ) -> None:
        """Expose exact root, directory, and regular-file identities and digest."""
        root = tmp_path / "tree"
        child = root / "nested"
        child.mkdir(parents=True)
        payload = child / "payload.bin"
        payload.write_bytes(b"payload")

        result = tests.u.Cli.atomic_inventory_physical_tree(root)

        tests.tm.ok(result)
        manifest = result.value
        tests.tm.that(manifest.root.path, eq=root)
        tests.tm.that(manifest.root.kind, eq="directory")
        tests.tm.that(
            tuple(entry.path for entry in manifest.entries), eq=(child, payload)
        )
        directory, file_entry = manifest.entries
        tests.tm.that(
            (directory.parent_device, directory.parent_inode),
            eq=(manifest.root.device, manifest.root.inode),
        )
        tests.tm.that(
            (file_entry.parent_device, file_entry.parent_inode),
            eq=(directory.device, directory.inode),
        )
        tests.tm.that(file_entry.size, eq=len(b"payload"))
        tests.tm.that(file_entry.sha256, eq=hashlib.sha256(b"payload").hexdigest())
        restored = tests.m.Cli.AtomicPhysicalTreeManifest.model_validate_json(
            manifest.model_dump_json(),
        )
        tests.tm.that(restored, eq=manifest)

    def test_cleanup_removes_exact_files_then_directories(self, tmp_path: Path) -> None:
        """Consume the exact manifest and remove the root without recursive delete."""
        root = tmp_path / "tree"
        deepest = root / "one" / "two"
        deepest.mkdir(parents=True)
        (root / "root.txt").write_text("root", encoding="utf-8")
        (deepest / "leaf.txt").write_text("leaf", encoding="utf-8")
        manifest = self._inventory(root)

        result = tests.u.Cli.atomic_cleanup_physical_tree_guarded(manifest)

        tests.tm.ok(result)
        tests.tm.fail(root.exists())

    @pytest.mark.parametrize("drift", ["unknown", "missing", "content", "metadata"])
    def test_manifest_drift_fails_before_any_effect(
        self,
        tmp_path: Path,
        drift: str,
    ) -> None:
        """Preserve the tree for every unknown, missing, or changed entry."""
        root = tmp_path / drift
        root.mkdir()
        protected = root / "protected.txt"
        target = root / "target.txt"
        protected.write_bytes(b"protected")
        target.write_bytes(b"before")
        manifest = self._inventory(root)
        if drift == "unknown":
            (root / "unknown.txt").write_bytes(b"unknown")
        elif drift == "missing":
            target.unlink()
        elif drift == "content":
            target.write_bytes(b"after")
        else:
            observed = target.stat()
            os.utime(
                target,
                ns=(observed.st_atime_ns, observed.st_mtime_ns + 1_000_000_000),
            )

        result = tests.u.Cli.atomic_cleanup_physical_tree_guarded(manifest)

        tests.tm.fail(result)
        tests.tm.that(protected.read_bytes(), eq=b"protected")
        if target.exists():
            expected = b"after" if drift == "content" else b"before"
            tests.tm.that(target.read_bytes(), eq=expected)

    def test_replaced_root_inode_is_preserved(self, tmp_path: Path) -> None:
        """Never apply an old manifest to a new tree at the same pathname."""
        root = tmp_path / "tree"
        root.mkdir()
        (root / "payload.txt").write_text("payload", encoding="utf-8")
        manifest = self._inventory(root)
        original = tmp_path / "original-tree"
        root.rename(original)
        root.mkdir()
        (root / "payload.txt").write_text("payload", encoding="utf-8")

        result = tests.u.Cli.atomic_cleanup_physical_tree_guarded(manifest)

        tests.tm.fail(result)
        tests.tm.that((root / "payload.txt").read_text(encoding="utf-8"), eq="payload")
        tests.tm.that(
            (original / "payload.txt").read_text(encoding="utf-8"), eq="payload"
        )

    @staticmethod
    def test_inventory_and_cleanup_treat_symlink_as_authenticated_leaf(
        tmp_path: Path,
    ) -> None:
        """Record and unlink an alias without traversing or touching its target."""
        target = tmp_path / "target"
        target.mkdir()
        (target / "owned.txt").write_text("owned", encoding="utf-8")
        root = tmp_path / "tree"
        root.mkdir()
        (root / "alias").symlink_to(target, target_is_directory=True)

        result = tests.u.Cli.atomic_inventory_physical_tree(root)

        tests.tm.ok(result)
        tests.tm.that(result.value.entries[0].kind, eq="symlink")
        tests.tm.that(result.value.entries[0].link_target, eq=str(target))
        tests.tm.ok(tests.u.Cli.atomic_cleanup_physical_tree_guarded(result.value))
        tests.tm.fail(root.exists())
        tests.tm.that((target / "owned.txt").read_text(encoding="utf-8"), eq="owned")

    @staticmethod
    def test_inventory_rejects_hardlinked_file(tmp_path: Path) -> None:
        """Refuse cleanup authority over a file with another physical name."""
        root = tmp_path / "tree"
        root.mkdir()
        payload = root / "payload.txt"
        payload.write_text("payload", encoding="utf-8")
        alias = tmp_path / "alias.txt"
        alias.hardlink_to(payload)

        result = tests.u.Cli.atomic_inventory_physical_tree(root)

        tests.tm.fail(result)
        tests.tm.that(payload.read_text(encoding="utf-8"), eq="payload")
        tests.tm.that(alias.read_text(encoding="utf-8"), eq="payload")

    @staticmethod
    def test_inventory_accepts_hardlinked_names_inside_the_tree(
        tmp_path: Path,
    ) -> None:
        """Prune authority covers an inode whose every name is inside the tree."""
        root = tmp_path / "tree"
        root.mkdir()
        payload = root / "payload.txt"
        payload.write_text("payload", encoding="utf-8")
        alias = root / "alias.txt"
        alias.hardlink_to(payload)

        result = tests.u.Cli.atomic_inventory_physical_tree(root)

        manifest = tests.tm.ok(result)
        tests.tm.that(
            {entry.path.name for entry in manifest.entries if entry.kind == "file"},
            eq={"payload.txt", "alias.txt"},
        )

    @staticmethod
    def test_inventory_accepts_hardlinked_names_inside_the_tree(
        tmp_path: Path,
    ) -> None:
        """Prune authority covers an inode whose every name is inside the tree."""
        root = tmp_path / "tree"
        root.mkdir()
        payload = root / "payload.txt"
        payload.write_text("payload", encoding="utf-8")
        alias = root / "alias.txt"
        alias.hardlink_to(payload)

        result = u.Cli.atomic_inventory_physical_tree(root)

        manifest = tm.ok(result)
        tm.that(
            {entry.path.name for entry in manifest.entries if entry.kind == "file"},
            eq={"payload.txt", "alias.txt"},
        )

    @staticmethod
    def test_inventory_rejects_special_node_causally(tmp_path: Path) -> None:
        """Reject a FIFO without opening, reading, or removing it."""
        root = tmp_path / "tree"
        root.mkdir()
        special = root / "fifo"
        os.mkfifo(special)

        result = tests.u.Cli.atomic_inventory_physical_tree(root)

        tests.tm.fail(result)
        tests.tm.that(result.exception, is_=OSError)
        tests.tm.that(result.error, has="not regular or a directory")
        tests.tm.ok(special.exists())

    def test_model_rejects_forged_topology(self, tmp_path: Path) -> None:
        """Keep outside paths, bind aliases, and device crossings unrepresentable."""
        root = tmp_path / "tree"
        root.mkdir()
        payload = root / "payload.txt"
        payload.write_text("payload", encoding="utf-8")
        manifest = self._inventory(root)
        entry = manifest.entries[0]
        for update in (
            {"path": tmp_path / "outside"},
            {"mount_id": entry.mount_id + 1},
            {"device": entry.device + 1},
        ):
            forged = entry.model_copy(update=update)
            with flext_infra.FlextInfraTestRunner.nodes.raises(tests.m.ValidationError):
                tests.m.Cli.AtomicPhysicalTreeManifest(
                    root=manifest.root, entries=(forged,)
                )

    def test_forged_parent_binding_fails_before_every_delete(
        self,
        tmp_path: Path,
    ) -> None:
        """Preserve the complete tree when integral preflight rejects its source."""
        root = tmp_path / "tree"
        root.mkdir()
        payload = root / "payload.txt"
        payload.write_text("payload", encoding="utf-8")
        manifest = self._inventory(root)
        forged_root = manifest.root.model_copy(
            update={"parent_inode": manifest.root.parent_inode + 1},
        )
        forged = manifest.model_copy(update={"root": forged_root})

        result = tests.u.Cli.atomic_cleanup_physical_tree_guarded(forged)

        tests.tm.fail(result)
        tests.tm.that(result.exception, is_=OSError)
        tests.tm.that(payload.read_text(encoding="utf-8"), eq="payload")

    @staticmethod
    def _inventory(root: Path) -> p.Cli.AtomicPhysicalTreeManifest:
        result = tests.u.Cli.atomic_inventory_physical_tree(root)
        tests.tm.ok(result)
        return result.value
