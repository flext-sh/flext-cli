"""Descriptor-only namespace effects for physical empty directories.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
import os
from typing import TYPE_CHECKING
from warnings import deprecated

from flext_cli._utilities import (
    FlextCliUtilitiesAtomicDirectoryNoreplace,
    FlextCliUtilitiesAtomicFileDescriptor,
)

if TYPE_CHECKING:
    from pathlib import Path
    from typing import ClassVar


if TYPE_CHECKING:
    from flext_cli import t


class FlextCliUtilitiesAtomicDirectoryDescriptor:
    """Canonical namespace owner."""

    _DIRECTORY_CREATE_MODE: ClassVar[int] = 0o700
    _SECURE_DIRECTORY_CREATE_MODE: ClassVar[int] = 0o700

    @staticmethod
    def require_read_capabilities(path: Path) -> None:
        """Fail before access when descriptor-bound directory reads are unavailable.

        Raises:
            OSError: If ``os.listdir not in os.supports_fd``.

        """
        if os.listdir not in os.supports_fd:
            message = "descriptor-bound directory listing is unsupported"
            raise OSError(errno.ENOTSUP, message, path)

    @staticmethod
    def require_directory_create_capabilities(path: Path) -> None:
        """Fail before mkdir unless creation, cleanup, and chmod are descriptor-bound.

        Raises:
            OSError: If ``not hasattr(os, 'fchmod')``.

        """
        FlextCliUtilitiesAtomicDirectoryDescriptor.require_read_capabilities(path)
        FlextCliUtilitiesAtomicDirectoryDescriptor._require_dir_fd(
            path,
            (("mkdir", os.mkdir), ("rmdir", os.rmdir)),
        )
        if not hasattr(os, "fchmod"):
            message = "descriptor-bound directory permission changes are unsupported"
            raise OSError(errno.ENOTSUP, message, path)

    @staticmethod
    def require_delete_capabilities(path: Path) -> None:
        """Fail before inspection unless guarded rmdir is descriptor-bound."""
        FlextCliUtilitiesAtomicDirectoryDescriptor.require_read_capabilities(path)
        FlextCliUtilitiesAtomicDirectoryDescriptor._require_dir_fd(
            path,
            (("rmdir", os.rmdir),),
        )

    @staticmethod
    def create_entry(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
    ) -> None:
        """Create one secure empty child through an authenticated parent descriptor."""
        FlextCliUtilitiesAtomicFileDescriptor.require_entry(parent, path)
        FlextCliUtilitiesAtomicFileDescriptor.assert_parent_unchanged(parent)
        os.mkdir(
            path.name,
            FlextCliUtilitiesAtomicDirectoryDescriptor._SECURE_DIRECTORY_CREATE_MODE,
            dir_fd=parent.descriptor,
        )

    @staticmethod
    def remove_entry(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
    ) -> None:
        """Remove one empty child through an authenticated parent descriptor."""
        FlextCliUtilitiesAtomicFileDescriptor.require_entry(parent, path)
        FlextCliUtilitiesAtomicFileDescriptor.assert_parent_unchanged(parent)
        os.rmdir(path.name, dir_fd=parent.descriptor)

    @staticmethod
    @deprecated(
        "compat: u.Cli.rename_entry_noreplace -> u.Cli.rename_noreplace; "
        "fix: call u.Cli.require_entry(parent, entry) and "
        "u.Cli.assert_parent_unchanged(parent) for source and destination, then "
        "u.Cli.rename_noreplace((source_parent.descriptor, source.name), "
        "(destination_parent.descriptor, destination.name), path=destination)",
    )
    def rename_entry_noreplace(
        source_parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        source: Path,
        destination_parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        destination: Path,
    ) -> None:
        """Move one child without clobbering during the one-week migration window."""
        for parent, entry in (
            (source_parent, source),
            (destination_parent, destination),
        ):
            FlextCliUtilitiesAtomicFileDescriptor.require_entry(parent, entry)
            FlextCliUtilitiesAtomicFileDescriptor.assert_parent_unchanged(parent)
        FlextCliUtilitiesAtomicDirectoryNoreplace.rename_noreplace(
            (source_parent.descriptor, source.name),
            (destination_parent.descriptor, destination.name),
            path=destination,
        )

    @staticmethod
    def _require_dir_fd(
        path: Path,
        operations: tuple[tuple[str, t.Cli.DirFdOperation], ...],
    ) -> None:
        missing = [
            name
            for name, operation in operations
            if operation not in os.supports_dir_fd
        ]
        if missing:
            message = (
                f"descriptor-bound directory operations are unsupported: {missing}"
            )
            raise OSError(errno.ENOTSUP, message, path)


__all__: list[str] = ["FlextCliUtilitiesAtomicDirectoryDescriptor"]
