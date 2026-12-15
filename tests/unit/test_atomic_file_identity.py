"""Physical-identity contracts for public atomic file operations.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
import hashlib
import os
import sys
from pathlib import Path

import flext_infra
import pytest

import tests
from tests import c


class TestsFlextCliAtomicFileIdentity:
    """Prove callers cannot authorize effects with only matching content."""

    @staticmethod
    def test_receipt_publication_retains_bytes_and_consumes_stage(
        tmp_path: Path,
    ) -> None:
        """Publication accepts complete receipts without loading payload bytes."""
        destination = tmp_path / "live.bin"
        staged = tmp_path / "staged.bin"
        payload = bytes(range(256)) * 16_385
        staged.write_bytes(payload)
        before = tests.tm.ok(tests.u.Cli.atomic_read_binary_file_receipt(destination))
        replacement = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_receipt(staged, required=True)
        )
        published = tests.tm.ok(
            tests.u.Cli.atomic_publish_staged_binary_file_receipt_guarded(
                before, replacement
            )
        )
        tests.tm.fail(staged.exists())
        tests.tm.that(destination.read_bytes(), eq=payload)
        tests.tm.that(published.sha256, eq=replacement.sha256)
        with tests.u.Cli.atomic_binary_file_reader(published) as reader:
            tests.tm.that(reader.read_range(len(payload) - 17, 17), eq=payload[-17:])

    @staticmethod
    @pytest.mark.parametrize("mutation", ["destination", "staged", "digest"])
    def test_receipt_publication_refuses_drift_before_replacement(
        tmp_path: Path, mutation: str
    ) -> None:
        """Every changed destination, staging version, or digest remains a failure."""
        destination = tmp_path / "live.bin"
        staged = tmp_path / "staged.bin"
        destination.write_bytes(b"original")
        staged.write_bytes(b"replacement")
        before = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_receipt(destination, required=True)
        )
        replacement = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_receipt(staged, required=True)
        )
        if mutation == "destination":
            destination.write_bytes(b"changed")
        elif mutation == "staged":
            staged.write_bytes(b"changed")
        else:
            replacement = tests.m.Cli.AtomicFileReceipt.model_validate({
                **replacement.model_dump(),
                "sha256": tests.u.Cli.sha256_bytes(b"foreign"),
            })
        concrete = tests.m.Cli.AtomicFileReceipt.model_validate(
            replacement.model_dump()
        )
        tests.tm.fail(
            tests.u.Cli.atomic_publish_staged_binary_file_receipt_guarded(
                before, concrete
            )
        )
        tests.tm.ok(staged.exists())
        tests.tm.that(
            destination.read_bytes(),
            eq=b"changed" if mutation == "destination" else b"original",
        )

    @staticmethod
    def test_receipt_optional_absence_and_required_size_guard(tmp_path: Path) -> None:
        """Byte-free capture retains explicit absence and rejects oversized input."""
        missing = tmp_path / "unmaterialized" / "missing.bin"
        receipt = tests.tm.ok(tests.u.Cli.atomic_read_binary_file_receipt(missing))
        tests.tm.that(receipt.device, eq=None)
        tests.tm.that(receipt.sha256, eq=None)
        tests.tm.fail(
            tests.u.Cli.atomic_read_binary_file_receipt(missing, required=True)
        )
        path = tmp_path / "receipt.bin"
        path.write_bytes(b"larger")
        failed = tests.u.Cli.atomic_read_binary_file_receipt(
            path, required=True, max_bytes=1
        )
        tests.tm.fail(failed)
        tests.tm.that(failed.exception, is_=OSError)

    @staticmethod
    def test_shallow_inventory_captures_namespace_without_child_payloads(
        tmp_path: Path,
    ) -> None:
        """Immediate elections include empty folders, files, and literal symlinks."""
        root = tmp_path / "namespace"
        root.mkdir()
        (root / "empty").mkdir()
        (root / "module.py").write_bytes(b"value = 1")
        (root / "alias.py").symlink_to("module.py")
        inventory = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_directory(root))
        tests.tm.that(
            tuple((entry.name, entry.kind) for entry in inventory.entries),
            eq=(("alias.py", "symlink"), ("empty", "directory"), ("module.py", "file")),
        )
        tests.tm.that(inventory.entries[0].link_target, eq="module.py")

    @staticmethod
    def test_receipt_and_scoped_ranges_match_authenticated_state(
        tmp_path: Path,
    ) -> None:
        """Receipt capture and repeated ranges retain the public snapshot contract."""
        path = tmp_path / "receipt.bin"
        payload = bytes(range(256))
        path.write_bytes(payload)
        receipt = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_receipt(path, required=True)
        )
        snapshot = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_state(path, required=True)
        )
        tests.tm.that(receipt.device, eq=snapshot.device)
        tests.tm.that(receipt.inode, eq=snapshot.inode)
        tests.tm.that(receipt.parent_inode, eq=snapshot.parent_inode)
        tests.tm.that(receipt.size, eq=len(payload))
        tests.tm.that(receipt.sha256, eq=tests.u.Cli.sha256_bytes(payload))
        with tests.u.Cli.atomic_binary_file_reader(receipt) as reader:
            tests.tm.that(reader.read_range(0, len(payload)), eq=payload)
            tests.tm.that(reader.read_range(17, 31), eq=payload[17:48])
        tests.tm.that(
            tests.tm.ok(tests.u.Cli.atomic_read_binary_file_range(receipt, 17, 31)),
            eq=payload[17:48],
        )

    @staticmethod
    @pytest.mark.parametrize("mutation", ["content", "identity"])
    def test_receipt_reader_rejects_change_during_consumption(
        tmp_path: Path, mutation: str
    ) -> None:
        """Scoped receipt reads reject content mutation and pathname replacement."""
        path = tmp_path / "receipt.bin"
        payload = bytes(range(256))
        path.write_bytes(payload)
        receipt = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_receipt(path, required=True)
        )

        def mutate_during_consumption() -> None:
            """Read one authenticated range, then change the captured receipt."""
            with tests.u.Cli.atomic_binary_file_reader(receipt) as reader:
                tests.tm.that(reader.read_range(0, len(payload)), eq=payload)
                if mutation == "content":
                    path.write_bytes(b"changed")
                else:
                    replacement = tmp_path / "replacement.bin"
                    replacement.write_bytes(payload)
                    replacement.replace(path)

        with flext_infra.FlextInfraTestRunner.nodes.raises(OSError, match="changed"):
            mutate_during_consumption()

    @staticmethod
    def test_authenticated_stream_retains_every_binary_byte(tmp_path: Path) -> None:
        """A fully consumed public stream agrees with the authenticated snapshot."""
        path = tmp_path / "stream.bin"
        payload = bytes(range(256)) * 16_385
        path.write_bytes(payload)
        digest = hashlib.sha256()
        size = 0
        for chunk in tests.u.Cli.atomic_iter_binary_file(path):
            size += len(chunk)
            digest.update(chunk)
        tests.tm.that(size, eq=len(payload))
        tests.tm.that(digest.hexdigest(), eq=tests.u.Cli.sha256_bytes(payload))
        tests.tm.that(
            tests.tm.ok(
                tests.u.Cli.atomic_read_binary_file_state(path, required=True)
            ).content,
            eq=payload,
        )

    @staticmethod
    @pytest.mark.parametrize("mutation", ["content", "identity"])
    def test_authenticated_stream_rejects_change_during_consumption(
        tmp_path: Path, mutation: str
    ) -> None:
        """Neither a changed inode nor changed bytes can complete authentication."""
        path = tmp_path / "stream.bin"
        path.write_bytes(bytes(range(256)) * 16_385)
        stream = iter(tests.u.Cli.atomic_iter_binary_file(path))
        tests.tm.that(bool(next(stream)))
        if mutation == "content":
            path.write_bytes(b"changed")
        else:
            replacement = tmp_path / "replacement.bin"
            replacement.write_bytes(b"another inode")
            replacement.replace(path)
        with flext_infra.FlextInfraTestRunner.nodes.raises(OSError, match="changed"):
            tuple(stream)

    @staticmethod
    def test_authenticated_stream_rejects_absence_and_symlink(tmp_path: Path) -> None:
        """Required streamed input cannot be missing or alias a foreign leaf."""
        path = tmp_path / "stream.bin"
        with flext_infra.FlextInfraTestRunner.nodes.raises(FileNotFoundError):
            tuple(tests.u.Cli.atomic_iter_binary_file(path))
        target = tmp_path / "target.bin"
        target.write_bytes(b"foreign input")
        path.symlink_to(target)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            OSError, match="not a regular file"
        ) as rejected:
            tuple(tests.u.Cli.atomic_iter_binary_file(path))
        tests.tm.that(rejected.value.errno, eq=errno.EINVAL)
        tests.tm.ok(path.is_symlink())
        tests.tm.that(target.read_bytes(), eq=b"foreign input")

    @staticmethod
    @pytest.mark.parametrize(c.ContextScope.OPERATION, ["write", "delete"])
    def test_guarded_symlink_failure_preserves_original_exception(
        tmp_path: Path,
        operation: str,
    ) -> None:
        """Keep the real filesystem exception available to a failing consumer."""
        destination = tmp_path / "atomic.bin"
        destination.write_bytes(b"planned")
        before = tests.u.Cli.atomic_read_binary_file_state(destination, required=True)
        tests.tm.ok(before)
        snapshot = before.value
        if snapshot.mode is None:
            pytest.fail("required atomic snapshot has no permission mode")
        target = tmp_path / "target.bin"
        original = b"independent target"
        target.write_bytes(original)
        modified_ns = target.stat().st_mtime_ns
        destination.unlink()
        destination.symlink_to(target)

        result = (
            tests.u.Cli.atomic_write_binary_file_guarded(
                snapshot,
                b"replacement",
                permission_mode=snapshot.mode,
            )
            if operation == "write"
            else tests.u.Cli.atomic_delete_binary_file_guarded(snapshot)
        )

        tests.tm.fail(result)
        tests.tm.ok(destination.is_symlink())
        tests.tm.that(target.read_bytes(), eq=original)
        tests.tm.that(target.stat().st_mtime_ns, eq=modified_ns)
        tests.tm.that(result.exception, is_=OSError)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            OSError, match="not a regular file"
        ) as raised:
            result.unwrap()
        tests.tm.ok(raised.value is result.exception)

    @staticmethod
    def test_exclusive_create_returns_exact_published_state(
        tmp_path: Path,
    ) -> None:
        """Create one absent binary file with its requested bytes and mode."""
        destination = tmp_path / "created.bin"

        result = tests.u.Cli.atomic_create_binary_file_guarded(
            destination,
            b"content",
            options=tests.m.Cli.AtomicWriteOptions(permission_mode=0o600),
        )

        tests.tm.ok(result)
        tests.tm.that(result.value.content, eq=b"content")
        tests.tm.that(result.value.mode, eq=0o600)
        tests.tm.that(destination.read_bytes(), eq=b"content")

    @staticmethod
    def test_exclusive_create_rejects_existing_destination(
        tmp_path: Path,
    ) -> None:
        """Preserve an existing file rather than treating create as overwrite."""
        destination = tmp_path / "existing.bin"
        destination.write_bytes(b"before")

        result = tests.u.Cli.atomic_create_binary_file_guarded(
            destination,
            b"after",
            options=tests.m.Cli.AtomicWriteOptions(permission_mode=0o600),
        )

        tests.tm.fail(result)
        tests.tm.that(destination.read_bytes(), eq=b"before")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_relative_write_fails_before_parent_creation(tmp_path: Path) -> None:
        """Reject a relative identity without creating its directory tree."""
        destination = Path("relative") / "atomic.txt"
        script = (
            "from pathlib import Path\n"
            "from flext_cli import u\n"
            "destination = Path('relative') / 'atomic.txt'\n"
            "result = u.Cli.atomic_write_text_file(destination, 'content')\n"
            "raise SystemExit(0 if result.failure and "
            "not destination.parent.exists() else 1)\n"
        )

        result = tests.u.Cli.run(
            (sys.executable, "-c", script),
            tests.m.Cli.RunRequest(cwd=tmp_path, check=False),
        )

        tests.tm.ok(result)
        tests.tm.ok(tests.u.Cli.process_succeeded(result.value.outcome))
        tests.tm.fail((tmp_path / destination.parent).exists())

    @staticmethod
    def test_delete_consumes_complete_snapshot(tmp_path: Path) -> None:
        """Delete the same physical version returned by the snapshot owner."""
        destination = tmp_path / "atomic.bin"
        destination.write_bytes(b"content")
        snapshot_result = tests.u.Cli.atomic_read_binary_file_state(
            destination,
            required=True,
        )
        tests.tm.ok(snapshot_result)
        snapshot = snapshot_result.value
        host_state = destination.lstat()
        parent_state = tmp_path.lstat()
        tests.tm.that(snapshot.parent_device, eq=parent_state.st_dev)
        tests.tm.that(snapshot.parent_inode, eq=parent_state.st_ino)
        tests.tm.that(snapshot.link_count, eq=1)
        tests.tm.that(
            snapshot.file_attributes,
            eq=getattr(host_state, "st_file_attributes", None),
        )
        tests.tm.that(
            snapshot.reparse_tag, eq=getattr(host_state, "st_reparse_tag", None)
        )

        result = tests.u.Cli.atomic_delete_binary_file_guarded(snapshot)

        tests.tm.ok(result)
        tests.tm.fail(destination.exists())

    @staticmethod
    def test_scratch_delete_removes_the_version_without_durability(
        tmp_path: Path,
    ) -> None:
        """A scratch delete keeps the CAS contract and only skips the parent fsync."""
        destination = tmp_path / "scratch.bin"
        destination.write_bytes(b"content")
        snapshot = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_state(destination, required=True),
        )

        result = tests.u.Cli.atomic_delete_binary_file_guarded(snapshot, durable=False)

        tests.tm.ok(result)
        tests.tm.fail(destination.exists())

    @staticmethod
    def test_delete_rejects_replacement_with_same_bytes_and_mode(
        tmp_path: Path,
    ) -> None:
        """Treat a new inode as stale even when bytes and mode are unchanged."""
        destination = tmp_path / "atomic.bin"
        destination.write_bytes(b"content")
        snapshot_result = tests.u.Cli.atomic_read_binary_file_state(
            destination,
            required=True,
        )
        tests.tm.ok(snapshot_result)
        snapshot = snapshot_result.value
        content = tests.tm.not_none(
            snapshot.content, msg="required atomic snapshot was absent"
        )
        mode = tests.tm.not_none(
            snapshot.mode, msg="required atomic snapshot was absent"
        )
        replacement = tmp_path / "replacement.bin"
        replacement.write_bytes(content)
        replacement.chmod(mode)
        Path(replacement).replace(destination)

        result = tests.u.Cli.atomic_delete_binary_file_guarded(snapshot)

        tests.tm.fail(result)
        tests.tm.that(destination.read_bytes(), eq=b"content")

    @staticmethod
    def test_delete_rejects_link_count_changed_after_snapshot(
        tmp_path: Path,
    ) -> None:
        """Reject a hard link added after the caller observed unique ownership."""
        destination = tmp_path / "atomic.bin"
        destination.write_bytes(b"content")
        snapshot_result = tests.u.Cli.atomic_read_binary_file_state(
            destination,
            required=True,
        )
        tests.tm.ok(snapshot_result)
        alias = tmp_path / "alias.bin"
        alias.hardlink_to(destination)

        result = tests.u.Cli.atomic_delete_binary_file_guarded(snapshot_result.value)

        tests.tm.fail(result)
        tests.tm.that(destination.read_bytes(), eq=b"content")
        tests.tm.that(alias.read_bytes(), eq=b"content")

    @staticmethod
    def test_guarded_write_rejects_link_count_changed_after_snapshot(
        tmp_path: Path,
    ) -> None:
        """Require unique ownership from plan through binary publication."""
        destination = tmp_path / "atomic.bin"
        destination.write_bytes(b"before")
        snapshot_result = tests.u.Cli.atomic_read_binary_file_state(
            destination,
            required=True,
        )
        tests.tm.ok(snapshot_result)
        snapshot = snapshot_result.value
        if snapshot.mode is None:
            message = "required atomic snapshot was absent"
            tests.tm.reject(message)
        alias = tmp_path / "alias.bin"
        alias.hardlink_to(destination)

        result = tests.u.Cli.atomic_write_binary_file_guarded(
            snapshot,
            b"after",
            permission_mode=snapshot.mode,
        )

        tests.tm.fail(result)
        tests.tm.that(destination.read_bytes(), eq=b"before")
        tests.tm.that(alias.read_bytes(), eq=b"before")

    @staticmethod
    def test_staged_publish_preserves_complete_physical_state(
        tmp_path: Path,
    ) -> None:
        """Move the authenticated staged inode and every available host field."""
        destination = tmp_path / "published.bin"
        staged = tmp_path / "staged.bin"
        staged.write_bytes(b"content")
        destination_result = tests.u.Cli.atomic_read_binary_file_state(destination)
        staged_result = tests.u.Cli.atomic_read_binary_file_state(staged, required=True)
        tests.tm.ok(destination_result)
        tests.tm.ok(staged_result)

        result = tests.u.Cli.atomic_publish_staged_binary_file_guarded(
            destination_result.value,
            staged_result.value,
        )

        tests.tm.ok(result)
        tests.tm.that(result.value.inode, eq=staged_result.value.inode)
        tests.tm.that(result.value.link_count, eq=1)
        tests.tm.that(
            result.value.file_attributes, eq=staged_result.value.file_attributes
        )
        tests.tm.that(result.value.reparse_tag, eq=staged_result.value.reparse_tag)
        tests.tm.that(destination.read_bytes(), eq=b"content")
        tests.tm.fail(staged.exists())

    @staticmethod
    def test_staged_publish_rejects_new_hard_link(tmp_path: Path) -> None:
        """Reject staging whose unique-link invariant changed after snapshot."""
        destination = tmp_path / "published.bin"
        staged = tmp_path / "staged.bin"
        staged.write_bytes(b"content")
        destination_result = tests.u.Cli.atomic_read_binary_file_state(destination)
        staged_result = tests.u.Cli.atomic_read_binary_file_state(staged, required=True)
        tests.tm.ok(destination_result)
        tests.tm.ok(staged_result)
        alias = tmp_path / "alias.bin"
        alias.hardlink_to(staged)

        result = tests.u.Cli.atomic_publish_staged_binary_file_guarded(
            destination_result.value,
            staged_result.value,
        )

        tests.tm.fail(result)
        tests.tm.fail(destination.exists())
        tests.tm.that(staged.read_bytes(), eq=b"content")
        tests.tm.that(alias.read_bytes(), eq=b"content")


class TestsFlextCliAtomicReadRefusal:
    """A receipt is read by its content identity; a refusal names what changed."""

    @staticmethod
    def test_a_new_hard_link_keeps_the_receipt_readable(tmp_path: Path) -> None:
        """Another name for the same inode moves only its link count and ctime.

        Why (aihub-vkb1j.25): a sandbox hard-linking one staged executable into
        several homes made every receipt of it unreadable (st_nlink 5 -> 9,
        st_ctime_ns moved) while its bytes, inode, size and mtime were equal.
        """
        path = tmp_path / "receipt.bin"
        path.write_bytes(b"payload")
        receipt = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_receipt(path, required=True)
        )
        (tmp_path / "second-name.bin").hardlink_to(path)

        with tests.u.Cli.atomic_binary_file_reader(receipt) as reader:
            tests.tm.that(reader.read_range(0, len(b"payload")), eq=b"payload")

    @staticmethod
    def test_a_rewrite_with_the_same_size_and_mtime_is_refused(
        tmp_path: Path,
    ) -> None:
        """Equal size and restored mtime never prove content: the digest decides."""
        path = tmp_path / "receipt.bin"
        path.write_bytes(b"payload")
        receipt = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_receipt(path, required=True)
        )
        prior = path.stat()
        path.write_bytes(b"PAYLOAD")
        os.utime(path, ns=(prior.st_atime_ns, prior.st_mtime_ns))

        with (
            flext_infra.FlextInfraTestRunner.nodes.raises(
                OSError, match="changed during authenticated read"
            ),
            tests.u.Cli.atomic_binary_file_reader(receipt),
        ):
            pass

    @staticmethod
    def test_a_swapped_file_is_refused_naming_the_changed_fields(
        tmp_path: Path,
    ) -> None:
        """A different inode at the receipted path is refused, naming the fields."""
        path = tmp_path / "receipt.bin"
        path.write_bytes(b"payload")
        receipt = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_receipt(path, required=True)
        )
        replacement = tmp_path / "replacement.bin"
        replacement.write_bytes(b"payload")
        replacement.replace(path)

        with (
            flext_infra.FlextInfraTestRunner.nodes.raises(
                OSError, match=r"changed: .*st_ino "
            ),
            tests.u.Cli.atomic_binary_file_reader(receipt),
        ):
            pass
