"""Publish planned file changes for every engine through one shared owner.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import TYPE_CHECKING

from filelock import FileLock

from flext_cli import c, r, settings
from flext_cli._utilities import FlextCliUtilitiesOutput
from flext_cli._utilities._files import (
    FlextCliUtilitiesFilesBinaryReads,
    FlextCliUtilitiesFilesGuardedPublication,
    FlextCliUtilitiesFilesWrites,
)

if TYPE_CHECKING:
    from collections.abc import MutableSequence, Sequence

    from filelock import BaseFileLock

    from flext_cli import p


class FlextCliUtilitiesFileChangesPublish:
    """Apply ``m.Cli.FileChange`` batches under one exclusive lock."""

    @staticmethod
    def file_changes_lock(lock_path: Path) -> BaseFileLock:
        """Return the reentrant exclusive lock shared by every writer of one scope.

        Returns:
            The per-path singleton ``filelock`` context manager.

        """
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        return FileLock(
            lock_path,
            timeout=c.Cli.FILE_CHANGES_LOCK_TIMEOUT_SECONDS,
            is_singleton=True,
        )

    @staticmethod
    def pending_file_changes(
        changes: Sequence[p.Cli.FileChange],
    ) -> tuple[p.Cli.FileChange, ...]:
        """Select the changes whose bytes or mode differ from the observed state.

        Returns:
            The changes publication would apply, in input order.

        """
        return tuple(
            change
            for change in changes
            if change.desired_content != change.before.content
            or (
                change.desired_mode is not None
                and change.desired_mode != change.before.mode
            )
        )

    @staticmethod
    def publish_file_changes(
        changes: Sequence[p.Cli.FileChange],
        *,
        lock_path: Path,
        directory_mode: int = c.Cli.FILE_CHANGES_DIRECTORY_MODE,
        nonsecret_source_paths: Sequence[Path] = (),
    ) -> p.Result[tuple[Path, ...]]:
        """Verify every observed state, then write or delete each changed file.

        No effect happens unless every destination still matches its observed
        state, including destinations whose desired bytes and mode are unchanged.
        Unchanged files are skipped; missing parents are created with
        exactly ``directory_mode``. ``nonsecret_source_paths`` explicitly
        attests Python sources for content digest diagnostics; all other
        destinations report only physical metadata and byte counts.

        Returns:
            The completed paths, or the first failure with its completed-path receipt.

        """
        result_type = r[tuple[Path, ...]]
        with FlextCliUtilitiesFileChangesPublish.file_changes_lock(lock_path):
            FlextCliUtilitiesOutput.debug(
                f"file_changes: verify pid={os.getpid()} "
                f"observed={len(changes)} lock={lock_path}"
            )
            verified = (
                FlextCliUtilitiesFilesGuardedPublication
            ).atomic_verify_binary_file_states(
                tuple(change.before for change in changes),
                nonsecret_source_paths=nonsecret_source_paths,
            )
            if verified.failure:
                return result_type.from_failure(verified)
            pending = FlextCliUtilitiesFileChangesPublish.pending_file_changes(changes)
            written: list[Path] = []
            for change in pending:
                evidence = FlextCliUtilitiesFileChangesPublish._publication_evidence(
                    change, nonsecret_source_paths
                )
                FlextCliUtilitiesOutput.debug(
                    f"file_changes: publish pid={os.getpid()} {evidence}"
                )
                published = FlextCliUtilitiesFileChangesPublish._publish(
                    change, directory_mode, written
                )
                if published.failure:
                    return result_type.fail(
                        published.error or "file publication failed",
                        error_code=published.error_code,
                        error_data={
                            **(published.error_data or {}),
                            "written_files": [str(path) for path in written],
                            "failed_paths": [str(change.path)],
                        },
                        exception=published.exception,
                    )
        return result_type.ok(tuple(written))

    @staticmethod
    def _publication_evidence(
        change: p.Cli.FileChange,
        nonsecret_source_paths: Sequence[Path],
    ) -> str:
        """Describe one pending publication without exposing secret bytes.

        Content digests are reported only for attested Python sources.

        Returns:
            The path, physical identity, byte counts, and attested digests.

        """
        before, desired = change.before.content, change.desired_content
        evidence = (
            f"path={change.path} before_inode={change.before.inode} "
            f"before_bytes={None if before is None else len(before)} "
            f"desired_bytes={None if desired is None else len(desired)}"
        )
        if change.path not in nonsecret_source_paths or change.path.suffix not in {
            ".py",
            ".pyi",
        }:
            return evidence
        digests = tuple(
            None
            if content is None
            else FlextCliUtilitiesFilesBinaryReads.sha256_bytes(content)
            for content in (before, desired)
        )
        return f"{evidence} before_sha256={digests[0]} desired_sha256={digests[1]}"

    @staticmethod
    def _publish(
        change: p.Cli.FileChange,
        directory_mode: int,
        published_paths: MutableSequence[Path],
    ) -> p.Result[bool]:
        if change.desired_content is None:
            return (FlextCliUtilitiesFilesWrites).atomic_delete_binary_file_guarded(
                change.before,
                published_paths=published_paths,
                durable=settings.cli_publish_durable,
            )
        before = change.before
        if before.parent_device is None:
            missing = [
                parent
                for parent in (change.path.parent, *change.path.parent.parents)
                if not parent.exists()
            ]
            try:
                for directory in reversed(missing):
                    directory.mkdir(mode=directory_mode)
                    directory.chmod(directory_mode)
            except OSError as exc:
                return r[bool].fail(
                    c.Cli.ERR_ENSURE_DIR_FAILED.format(error=exc), exception=exc
                )
            observed = FlextCliUtilitiesFilesBinaryReads.atomic_read_binary_file_state(
                change.path,
            )
            if observed.failure:
                return r[bool].from_failure(observed)
            before = observed.value
        return FlextCliUtilitiesFilesWrites.atomic_write_binary_file_guarded(
            before,
            change.desired_content,
            permission_mode=change.desired_mode,
            published_paths=published_paths,
            durability=(
                c.Cli.WriteDurability.DURABLE
                if settings.cli_publish_durable
                else c.Cli.WriteDurability.SCRATCH
            ),
        )


__all__: list[str] = ["FlextCliUtilitiesFileChangesPublish"]
