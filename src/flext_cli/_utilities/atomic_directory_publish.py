"""Guarded no-clobber publication of caller-owned staged directories.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
import os
from typing import TYPE_CHECKING

from flext_cli import _utilities
from flext_cli._utilities import FlextCliUtilitiesAtomicFileDescriptor

if TYPE_CHECKING:
    from pathlib import Path
    from typing import Never

    from flext_cli import p


class FlextCliUtilitiesAtomicDirectoryPublish:
    """Canonical namespace owner."""

    @staticmethod
    def publish_guarded_staged_empty_directory(
        destination_before: p.Cli.AtomicDirectoryState,
        staged: p.Cli.AtomicDirectoryState,
    ) -> p.Cli.AtomicDirectoryState:
        """Move one exact empty directory into an exact absent destination.

        Linux uses ``renameat2(RENAME_NOREPLACE)`` so a concurrent destination can
        never be overwritten. Windows is accepted only when descriptor-relative
        ``os.rename`` is available with its documented no-replace behavior. Other
        platforms fail before effects. Source identity still requires every writer
        to honor the caller's exclusive cooperative lock.

        Returns:
            The resulting ``m.Cli.AtomicDirectoryState``.

        Raises:
            OSError: If ``destination == staged_path``.

        """
        destination = _utilities.FlextCliUtilitiesAtomicFilePath.validate_atomic_path(
            destination_before.path,
        )
        staged_path = (_utilities.FlextCliUtilitiesAtomicFilePath).validate_atomic_path(
            staged.path
        )
        if destination == staged_path:
            message = "staged directory and destination must differ"
            raise OSError(errno.EINVAL, message, destination)
        _utilities.FlextCliUtilitiesAtomicDirectoryModel.require_absent(
            destination_before,
            purpose="published",
        )
        _utilities.FlextCliUtilitiesAtomicDirectoryModel.require_directory_existing(
            staged, purpose="staged"
        )
        (
            _utilities.FlextCliUtilitiesAtomicDirectoryDescriptor
        ).require_publish_capabilities(
            staged_path,
            destination,
        )
        with _utilities.FlextCliUtilitiesAtomicFileModel.publication_parents(
            (destination, staged_path),
            (destination_before, staged),
            subject="directory",
            replace=False,
        ) as (destination_parent, staged_parent):
            FlextCliUtilitiesAtomicDirectoryPublish._require_destination_absent(
                destination_before,
                destination_parent,
                destination,
            )
            authenticated = (
                FlextCliUtilitiesAtomicDirectoryPublish._authenticated_staged(
                    staged,
                    staged_parent,
                    staged_path,
                )
            )
            FlextCliUtilitiesAtomicDirectoryPublish._require_same_filesystem(
                destination,
                destination_parent,
                staged_parent,
                authenticated,
            )
            _utilities.FlextCliUtilitiesAtomicFileDurability.sync_replacement(
                staged_parent,
                destination_parent,
            )
            FlextCliUtilitiesAtomicDirectoryPublish._require_destination_absent(
                destination_before,
                destination_parent,
                destination,
            )
            authenticated = (
                FlextCliUtilitiesAtomicDirectoryPublish._authenticated_staged(
                    staged,
                    staged_parent,
                    staged_path,
                )
            )
            (
                _utilities.FlextCliUtilitiesAtomicDirectoryDescriptor
            ).rename_entry_noreplace(
                staged_parent,
                staged_path,
                destination_parent,
                destination,
            )
            try:
                _utilities.FlextCliUtilitiesAtomicFileDurability.sync_replacement(
                    staged_parent,
                    destination_parent,
                )
                return FlextCliUtilitiesAtomicDirectoryPublish._published_state(
                    destination_parent,
                    destination,
                    staged_parent,
                    staged_path,
                    staged,
                )
            except OSError as post_error:
                FlextCliUtilitiesAtomicDirectoryPublish._raise_post_publication_failure(
                    destination,
                    post_error,
                )

    @staticmethod
    def _require_destination_absent(
        planned: p.Cli.AtomicDirectoryState,
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
    ) -> None:
        observed = (
            _utilities.FlextCliUtilitiesAtomicDirectoryState
        ).directory_destination_state(
            path,
            parent=parent,
        )
        _utilities.FlextCliUtilitiesAtomicDirectoryModel.require_directory_observed(
            planned, observed
        )
        FlextCliUtilitiesAtomicFileDescriptor.assert_parent_unchanged(parent)

    @staticmethod
    def _authenticated_staged(
        planned: p.Cli.AtomicDirectoryState,
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
    ) -> os.stat_result:
        observed = (
            _utilities.FlextCliUtilitiesAtomicDirectoryState
        ).directory_destination_state(
            path,
            parent=parent,
        )
        _utilities.FlextCliUtilitiesAtomicDirectoryModel.require_directory_observed(
            planned, observed
        )
        if observed is None:
            message = f"atomic staged directory disappeared: {path}"
            raise OSError(errno.ESTALE, message, path)
        authenticated = (
            _utilities.FlextCliUtilitiesAtomicDirectoryState
        ).read_empty_state(
            parent,
            path,
            observed,
        )
        _utilities.FlextCliUtilitiesAtomicDirectoryModel.require_directory_observed(
            planned, authenticated
        )
        return authenticated

    @staticmethod
    def _require_same_filesystem(
        destination: Path,
        destination_parent: (FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor),
        staged_parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        staged: os.stat_result,
    ) -> None:
        device = destination_parent.state.st_dev
        if staged_parent.state.st_dev != device or staged.st_dev != device:
            message = "staged directory and destination span filesystems"
            raise OSError(errno.EXDEV, message, destination)

    @staticmethod
    def _published_state(
        destination_parent: (FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor),
        destination: Path,
        staged_parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        staged_path: Path,
        staged: p.Cli.AtomicDirectoryState,
    ) -> p.Cli.AtomicDirectoryState:
        if (
            _utilities.FlextCliUtilitiesAtomicDirectoryState
        ).directory_destination_state(
            staged_path,
            parent=staged_parent,
        ) is not None:
            message = f"staged directory name exists after publication: {staged_path}"
            raise OSError(errno.ESTALE, message, staged_path)
        observed = (
            _utilities.FlextCliUtilitiesAtomicDirectoryState
        ).directory_destination_state(
            destination,
            parent=destination_parent,
        )
        if observed is None:
            message = f"published directory is missing: {destination}"
            raise OSError(errno.ESTALE, message, destination)
        authenticated = (
            _utilities.FlextCliUtilitiesAtomicDirectoryState
        ).read_empty_state(
            destination_parent,
            destination,
            observed,
        )
        _utilities.FlextCliUtilitiesAtomicDirectoryModel.require_directory_observed(
            staged, authenticated
        )
        return _utilities.FlextCliUtilitiesAtomicDirectoryModel.from_observed(
            destination,
            destination_parent.state,
            authenticated,
        )

    @staticmethod
    def _raise_post_publication_failure(destination: Path, error: OSError) -> Never:
        message = (
            "atomic directory rename completed but durability "
            "or live-state proof failed: "
            f"{error}"
        )
        raise OSError(errno.EIO, message, destination) from error


__all__: list[str] = ["FlextCliUtilitiesAtomicDirectoryPublish"]
