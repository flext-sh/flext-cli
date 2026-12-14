"""Guarded nonrecursive deletion owner for one physical empty directory.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
from typing import TYPE_CHECKING

from flext_cli import _utilities

if TYPE_CHECKING:
    from flext_cli import p


class FlextCliUtilitiesAtomicDirectoryDelete:
    """Canonical namespace owner."""

    @staticmethod
    def remove_guarded_empty_directory(
        state: p.Cli.AtomicDirectoryState,
        *,
        durable: bool = True,
    ) -> None:
        """Remove the exact empty-directory version authorized by the caller.

        ``durable=False`` skips the parent fsync, for scratch state no reader
        recovers after a crash.

        Raises:
            OSError: If ``observed is None``; or if ``current is None or
            file_read.state_key(current) != file_read.state_key(authenticated)``; or if
            ``directory_state.directory_destination_state(path, parent=parent)
            is not None``.

        """
        path = (_utilities.FlextCliUtilitiesAtomicFilePath).validate_atomic_path(
            state.path
        )
        _utilities.FlextCliUtilitiesAtomicDirectoryModel.require_directory_existing(
            state, purpose="deleted"
        )
        (
            _utilities.FlextCliUtilitiesAtomicDirectoryDescriptor
        ).require_delete_capabilities(path)
        with (_utilities.FlextCliUtilitiesAtomicFileDescriptor).parent_descriptor(
            path
        ) as parent:
            _utilities.FlextCliUtilitiesAtomicFileModel.require_parent(
                state, parent.state, subject="directory"
            )
            observed = (
                _utilities.FlextCliUtilitiesAtomicDirectoryState
            ).directory_destination_state(
                path,
                parent=parent,
            )
            _utilities.FlextCliUtilitiesAtomicDirectoryModel.require_directory_observed(
                state, observed
            )
            if observed is None:
                message = f"atomic directory disappeared before delete: {path}"
                raise OSError(errno.ESTALE, message, path)
            authenticated = (
                _utilities.FlextCliUtilitiesAtomicDirectoryState
            ).read_empty_state(
                parent,
                path,
                observed,
            )
            _utilities.FlextCliUtilitiesAtomicDirectoryModel.require_directory_observed(
                state, authenticated
            )
            current = (
                _utilities.FlextCliUtilitiesAtomicDirectoryState
            ).directory_destination_state(
                path,
                parent=parent,
            )
            _utilities.FlextCliUtilitiesAtomicDirectoryModel.require_directory_observed(
                state, current
            )
            if current is None or _utilities.FlextCliUtilitiesAtomicFileRead.state_key(
                current,
            ) != _utilities.FlextCliUtilitiesAtomicFileRead.state_key(
                authenticated,
            ):
                message = f"atomic directory changed immediately before rmdir: {path}"
                raise OSError(errno.ESTALE, message, path)
            (_utilities.FlextCliUtilitiesAtomicDirectoryDescriptor).remove_entry(
                parent, path
            )
            if durable:
                _utilities.FlextCliUtilitiesAtomicFileDurability.sync_parent(parent)
            if (
                _utilities.FlextCliUtilitiesAtomicDirectoryState
            ).directory_destination_state(
                path,
                parent=parent,
            ) is not None:
                message = f"atomic directory still exists after rmdir: {path}"
                raise OSError(errno.ESTALE, message, path)


__all__: list[str] = ["FlextCliUtilitiesAtomicDirectoryDelete"]
