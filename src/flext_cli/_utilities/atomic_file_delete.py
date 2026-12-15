"""Public guarded deletion for transaction rollback under a caller-held lock.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
from typing import TYPE_CHECKING

from flext_cli import _utilities

if TYPE_CHECKING:
    from collections.abc import MutableSequence
    from pathlib import Path

    from flext_cli import p


class FlextCliUtilitiesAtomicFileDelete:
    """Canonical namespace owner."""

    @staticmethod
    def remove_guarded_file(
        state: p.Cli.AtomicFileState,
        *,
        published_paths: MutableSequence[Path] | None = None,
        durable: bool = True,
    ) -> None:
        """Unlink the complete physical file version authorized by the caller.

        The receipt records the native unlink before durability and final proof;
        those later failures retain the original exception and the physical effect.
        ``durable=False`` skips the parent fsync, for scratch state no reader
        recovers after a crash.

        Raises:
            OSError: If ``file_state.file_destination_state(path, parent=parent) is not
            None``.

        """
        path = (_utilities.FlextCliUtilitiesAtomicFilePath).validate_atomic_path(
            state.path
        )
        content, mode, _identity = (
            _utilities.FlextCliUtilitiesAtomicFileModel
        ).require_existing(
            state,
            purpose="deleted",
        )
        with _utilities.FlextCliUtilitiesAtomicFileDescriptor.parent_descriptor(
            path,
            unlink=True,
        ) as parent:
            (_utilities.FlextCliUtilitiesAtomicFileModel).require_parent(
                state, parent.state
            )
            expected = (
                _utilities.FlextCliUtilitiesAtomicFileState
            ).linked_file_destination_state(
                path,
                parent=parent,
            )
            (_utilities.FlextCliUtilitiesAtomicFileModel).require_observed(
                state, expected
            )
            _utilities.FlextCliUtilitiesAtomicFileState.validate_precondition(
                path,
                expected,
                content,
                parent=parent,
            )
            _utilities.FlextCliUtilitiesAtomicFileMode.validate_mode_precondition(
                path,
                expected,
                mode,
            )
            _utilities.FlextCliUtilitiesAtomicFileState.assert_destination_unchanged(
                path,
                expected,
                parent=parent,
            )
            _utilities.FlextCliUtilitiesAtomicFileDescriptor.unlink_entry(parent, path)
            if published_paths is not None:
                published_paths.append(path)
            if durable:
                _utilities.FlextCliUtilitiesAtomicFileDurability.sync_parent(parent)
            if (
                _utilities.FlextCliUtilitiesAtomicFileState.file_destination_state(
                    path, parent=parent
                )
                is not None
            ):
                message = f"atomic destination still exists after delete: {path}"
                raise OSError(errno.ESTALE, message, path)


__all__: list[str] = ["FlextCliUtilitiesAtomicFileDelete"]
