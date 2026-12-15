"""Authenticated cleanup for a failed guarded empty-directory creation.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
import os
from typing import TYPE_CHECKING

from flext_cli import _utilities

if TYPE_CHECKING:
    from pathlib import Path

    from flext_cli._utilities import FlextCliUtilitiesAtomicFileDescriptor


class FlextCliUtilitiesAtomicDirectoryCleanup:
    """Canonical namespace owner."""

    @staticmethod
    def remove_created_directory(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
        identity: tuple[int, int] | None,
        operation_error: BaseException,
    ) -> None:
        """Remove only the still-empty inode created by the failed operation."""
        cleanup_errors: list[OSError] = []
        try:
            FlextCliUtilitiesAtomicDirectoryCleanup._remove_created_directory(
                parent,
                path,
                identity,
            )
        except OSError as cleanup_error:
            cleanup_errors.append(cleanup_error)
        if cleanup_errors:
            _utilities.FlextCliUtilitiesAtomicParentFailure.raise_combined_failure(
                path,
                operation_error,
                cleanup_errors,
                ("atomic directory creation", "cleanup"),
            )

    @staticmethod
    def _remove_created_directory(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
        identity: tuple[int, int] | None,
    ) -> None:
        state = (
            _utilities.FlextCliUtilitiesAtomicDirectoryState
        ).directory_destination_state(
            path,
            parent=parent,
        )
        if state is None:
            _utilities.FlextCliUtilitiesAtomicFileDurability.sync_parent(parent)
            return
        owned_identity = (
            FlextCliUtilitiesAtomicDirectoryCleanup._require_cleanup_identity(
                path,
                state,
                identity,
            )
        )
        authenticated = (
            _utilities.FlextCliUtilitiesAtomicDirectoryState
        ).read_empty_state(
            parent,
            path,
            state,
        )
        _utilities.FlextCliUtilitiesAtomicFilePath.require_identity(
            path, authenticated, owned_identity, subject="directory"
        )
        current = (
            _utilities.FlextCliUtilitiesAtomicDirectoryState
        ).directory_destination_state(
            path,
            parent=parent,
        )
        FlextCliUtilitiesAtomicDirectoryCleanup._require_unchanged_cleanup_state(
            path,
            current,
            authenticated,
        )
        _utilities.FlextCliUtilitiesAtomicDirectoryDescriptor.remove_entry(parent, path)
        _utilities.FlextCliUtilitiesAtomicFileDurability.sync_parent(parent)

    @staticmethod
    def _require_cleanup_identity(
        path: Path,
        state: os.stat_result,
        identity: tuple[int, int] | None,
    ) -> tuple[int, int]:
        if identity is None:
            message = f"refusing unauthenticated directory cleanup: {path}"
            raise OSError(errno.ESTALE, message, path)
        _utilities.FlextCliUtilitiesAtomicFilePath.require_identity(
            path, state, identity, subject="directory"
        )
        return identity

    @staticmethod
    def _require_unchanged_cleanup_state(
        path: Path,
        current: os.stat_result | None,
        authenticated: os.stat_result,
    ) -> None:
        if current is None:
            message = f"atomic directory changed before cleanup: {path}"
            raise OSError(errno.ESTALE, message, path)
        if _utilities.FlextCliUtilitiesAtomicFileRead.state_key(
            current,
        ) != _utilities.FlextCliUtilitiesAtomicFileRead.state_key(authenticated):
            message = f"atomic directory changed before cleanup: {path}"
            raise OSError(errno.ESTALE, message, path)


__all__: list[str] = ["FlextCliUtilitiesAtomicDirectoryCleanup"]
