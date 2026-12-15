"""Public guarded publication of caller-owned staged files.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
import os
from typing import TYPE_CHECKING

import flext_cli
from flext_cli import _utilities

if TYPE_CHECKING:
    from flext_cli import p


if TYPE_CHECKING:
    from pathlib import Path


class FlextCliUtilitiesAtomicFilePublish:
    """Canonical namespace owner."""

    @staticmethod
    def publish_guarded_staged_file(
        destination_before: p.Cli.AtomicFileState | flext_cli.m.Cli.AtomicFileReceipt,
        staged: p.Cli.AtomicFileState | flext_cli.m.Cli.AtomicFileReceipt,
    ) -> os.stat_result:
        """Move one exact caller-owned staged file over an exact destination state.

        The caller owns both the cooperative lock and staged-file lifecycle.  A
        failure before replacement leaves the staged path in place. A completed
        replace consumes it; any subsequent validation failure requires the caller's
        journal to classify the destination. Every changed physical parent directory
        is synced after a completed replacement.

        Returns:
            The resulting ``os.stat_result``.

        Raises:
            FileNotFoundError: If ``staged_state is None``.
            OSError: If ``destination == staged_path``.

        """
        destination, staged_path = FlextCliUtilitiesAtomicFilePublish._validated_paths(
            destination_before,
            staged,
        )
        staged_payload, staged_mode, staged_identity, staged_proof = (
            FlextCliUtilitiesAtomicFilePublish._resolve_staged(staged_path, staged)
        )
        destination_payload = (
            FlextCliUtilitiesAtomicFilePublish._resolve_destination_payload(
                destination_before,
            )
        )
        _utilities.FlextCliUtilitiesAtomicFileMode.validate_guarded_mode_tuple(
            destination,
            destination_payload,
            destination_before.mode,
        )
        _utilities.FlextCliUtilitiesAtomicFilePublishChecks.validate_identity(
            staged_path,
            staged_identity,
            label="staged_identity",
        )
        with _utilities.FlextCliUtilitiesAtomicFileModel.publication_parents(
            (destination, staged_path),
            (destination_before, staged),
            subject="file",
            replace=True,
        ) as (destination_parent, staged_parent):
            destination_state = (
                _utilities.FlextCliUtilitiesAtomicFileState
            ).linked_file_destination_state(
                destination,
                parent=destination_parent,
            )
            _utilities.FlextCliUtilitiesAtomicFileModel.require_observed(
                destination_before,
                destination_state,
            )
            _utilities.FlextCliUtilitiesAtomicFilePublishChecks.validate_version(
                destination_parent,
                destination,
                destination_state,
                (destination_payload, destination_before.mode),
            )
            staged_state = (
                _utilities.FlextCliUtilitiesAtomicFileState
            ).linked_file_destination_state(
                staged_path,
                parent=staged_parent,
            )
            if staged_state is None:
                message = f"atomic staged file is missing: {staged_path}"
                raise FileNotFoundError(errno.ENOENT, message, staged_path)
            (_utilities.FlextCliUtilitiesAtomicFileModel).require_observed(
                staged, staged_state
            )
            if isinstance(
                staged, flext_cli.m.Cli.AtomicFileReceipt
            ) and staged.version_key != (
                _utilities.FlextCliUtilitiesAtomicFileRead
            ).state_key(staged_state):
                message = f"atomic staged receipt version changed: {staged_path}"
                raise OSError(errno.ESTALE, message, staged_path)
            if (
                isinstance(destination_before, flext_cli.m.Cli.AtomicFileReceipt)
                and destination_state is not None
                and destination_before.version_key
                != (_utilities.FlextCliUtilitiesAtomicFileRead).state_key(
                    destination_state
                )
            ):
                message = f"atomic destination receipt version changed: {destination}"
                raise OSError(errno.ESTALE, message, destination)
            _utilities.FlextCliUtilitiesAtomicFilePublishChecks.require_distinct_inode(
                destination,
                destination_state,
                staged_identity,
            )
            _utilities.FlextCliUtilitiesAtomicFilePublishChecks.validate_devices(
                destination,
                destination_parent,
                staged_parent,
                flext_cli.m.Cli.ObservedFile(path=staged_path, state=staged_state),
            )
            _utilities.FlextCliUtilitiesAtomicFilePublishChecks.validate_version(
                staged_parent, staged_path, staged_state, (staged_payload, staged_mode)
            )
            _utilities.FlextCliUtilitiesAtomicFileState.assert_destination_unchanged(
                destination,
                destination_state,
                parent=destination_parent,
            )
            _utilities.FlextCliUtilitiesAtomicFileState.assert_temporary_owned(
                staged_path,
                staged_identity,
                parent=staged_parent,
            )
            _utilities.FlextCliUtilitiesAtomicFileDescriptor.replace_entry(
                staged_parent,
                staged_path,
                destination_parent,
                destination,
            )
            _utilities.FlextCliUtilitiesAtomicFileDurability.sync_replacement(
                staged_parent,
                destination_parent,
            )
            published = (
                _utilities.FlextCliUtilitiesAtomicFilePublishChecks
            ).validate_publication(
                destination_parent,
                destination,
                staged_parent,
                staged_proof,
            )
            _utilities.FlextCliUtilitiesAtomicFileModel.require_observed(
                staged,
                published,
                path=destination,
            )
            return published

    @staticmethod
    def _validated_paths(
        destination_before: p.Cli.AtomicFileState | flext_cli.m.Cli.AtomicFileReceipt,
        staged: p.Cli.AtomicFileState | flext_cli.m.Cli.AtomicFileReceipt,
    ) -> tuple[Path, Path]:
        """Validate both atomic paths and require a distinct staged destination.

        Returns:
            The validated ``(destination, staged_path)`` pair.

        Raises:
            OSError: If the staged path equals the atomic destination.

        """
        destination = _utilities.FlextCliUtilitiesAtomicFilePath.validate_atomic_path(
            destination_before.path,
        )
        staged_path = (_utilities.FlextCliUtilitiesAtomicFilePath).validate_atomic_path(
            staged.path
        )
        if destination == staged_path:
            message = "staged file and atomic destination must differ"
            raise OSError(errno.EINVAL, message, destination)
        return (destination, staged_path)

    @staticmethod
    def _resolve_staged(
        staged_path: Path,
        staged: p.Cli.AtomicFileState | flext_cli.m.Cli.AtomicFileReceipt,
    ) -> tuple[
        bytes | flext_cli.m.Cli.AtomicFileReceipt,
        int,
        tuple[int, int],
        flext_cli.m.Cli.StagedFile | flext_cli.m.Cli.AtomicFileReceipt,
    ]:
        """Resolve the staged payload, mode, identity, and publication proof.

        Returns:
            The resulting ``(payload, mode, identity, proof)`` quadruple.

        Raises:
            FileNotFoundError: If the staged receipt metadata is absent.

        """
        if isinstance(staged, flext_cli.m.Cli.AtomicFileReceipt):
            if staged.mode is None or staged.device is None or staged.inode is None:
                raise FileNotFoundError(
                    errno.ENOENT, "staged receipt is absent", staged_path
                )
            return (staged, staged.mode, (staged.device, staged.inode), staged)
        staged_bytes, staged_mode, staged_identity = (
            _utilities.FlextCliUtilitiesAtomicFileModel.require_existing(
                staged,
                purpose="staged",
            )
        )
        return (
            staged_bytes,
            staged_mode,
            staged_identity,
            flext_cli.m.Cli.StagedFile(
                path=staged_path,
                content=staged_bytes,
                mode=staged_mode,
                identity=staged_identity,
            ),
        )

    @staticmethod
    def _resolve_destination_payload(
        destination_before: p.Cli.AtomicFileState | flext_cli.m.Cli.AtomicFileReceipt,
    ) -> bytes | flext_cli.m.Cli.AtomicFileReceipt | None:
        """Resolve the guarded destination payload from the before-state.

        Returns:
            The destination payload bytes, receipt, or ``None`` when absent.

        """
        if isinstance(destination_before, flext_cli.m.Cli.AtomicFileReceipt):
            return destination_before if destination_before.device is not None else None
        return destination_before.content


__all__: list[str] = ["FlextCliUtilitiesAtomicFilePublish"]
