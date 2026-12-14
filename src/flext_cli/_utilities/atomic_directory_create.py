"""Guarded creation owner for one physical empty directory.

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

    from flext_cli import p


class FlextCliUtilitiesAtomicDirectoryCreate:
    """Canonical namespace owner."""

    @staticmethod
    def create_guarded_empty_directory(
        before: p.Cli.AtomicDirectoryState,
        *,
        permission_mode: int,
        durable: bool = True,
    ) -> p.Cli.AtomicDirectoryState:
        """Create one directory only from an exact absent state under caller lock.

        ``durable=False`` skips the new directory's and its parent's fsync.

        Returns:
            The resulting ``m.Cli.AtomicDirectoryState``.

        Raises:
            OSError: If ``mode is None``.

        """
        path = (_utilities.FlextCliUtilitiesAtomicFilePath).validate_atomic_path(
            before.path
        )
        (_utilities.FlextCliUtilitiesAtomicDirectoryModel).require_absent(
            before, purpose="created"
        )
        mode = _utilities.FlextCliUtilitiesAtomicFileMode.validate_mode(
            permission_mode,
            label="permission_mode",
        )
        if mode is None:
            message = "permission_mode is required for atomic directory creation"
            raise OSError(errno.EINVAL, message, path)
        (
            _utilities.FlextCliUtilitiesAtomicDirectoryDescriptor
        ).require_directory_create_capabilities(path)
        with FlextCliUtilitiesAtomicFileDescriptor.parent_descriptor(path) as parent:
            _utilities.FlextCliUtilitiesAtomicFileModel.require_parent(
                before, parent.state, subject="directory"
            )
            observed = (
                _utilities.FlextCliUtilitiesAtomicDirectoryState
            ).directory_destination_state(
                path,
                parent=parent,
            )
            _utilities.FlextCliUtilitiesAtomicDirectoryModel.require_directory_observed(
                before, observed
            )
            created = False
            identity: tuple[int, int] | None = None
            try:
                (_utilities.FlextCliUtilitiesAtomicDirectoryDescriptor).create_entry(
                    parent, path
                )
                created = True
                initial = FlextCliUtilitiesAtomicDirectoryCreate._require_created_state(
                    parent,
                    path,
                )
                identity = (initial.st_dev, initial.st_ino)
                authenticated = (
                    FlextCliUtilitiesAtomicDirectoryCreate._initialize_created(
                        parent,
                        path,
                        initial,
                        mode,
                        durable=durable,
                    )
                )
            except BaseException as operation_error:
                if created:
                    (
                        _utilities.FlextCliUtilitiesAtomicDirectoryCleanup
                    ).remove_created_directory(
                        parent,
                        path,
                        identity,
                        operation_error,
                    )
                raise
            return _utilities.FlextCliUtilitiesAtomicDirectoryModel.from_observed(
                path,
                parent.state,
                authenticated,
            )

    @staticmethod
    def _require_created_state(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
    ) -> os.stat_result:
        initial = (
            _utilities.FlextCliUtilitiesAtomicDirectoryState
        ).directory_destination_state(
            path,
            parent=parent,
        )
        if initial is None:
            message = f"atomic directory missing immediately after mkdir: {path}"
            raise OSError(errno.ESTALE, message, path)
        return initial

    @staticmethod
    def _initialize_created(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
        initial: os.stat_result,
        mode: int,
        *,
        durable: bool,
    ) -> os.stat_result:
        final = _utilities.FlextCliUtilitiesAtomicDirectoryState.initialize_empty_state(
            parent,
            path,
            initial,
            mode,
            durable=durable,
        )
        _utilities.FlextCliUtilitiesAtomicFilePath.require_identity(
            path, final, (initial.st_dev, initial.st_ino), subject="directory"
        )
        if durable:
            _utilities.FlextCliUtilitiesAtomicFileDurability.sync_parent(parent)
        return _utilities.FlextCliUtilitiesAtomicDirectoryState.read_empty_state(
            parent,
            path,
            final,
        )


__all__: list[str] = ["FlextCliUtilitiesAtomicDirectoryCreate"]
