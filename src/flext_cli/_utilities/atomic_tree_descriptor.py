"""Low-level descriptor measurements for physical-tree ownership.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
import hashlib
import os
import stat
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from flext_cli import _utilities
from flext_cli._utilities import (
    FlextCliUtilitiesAtomicFileDescriptor,
    FlextCliUtilitiesAtomicFileRead,
)

if TYPE_CHECKING:
    from typing import Never


class FlextCliUtilitiesAtomicTreeDescriptor:
    """Canonical namespace owner."""

    @staticmethod
    def measure_authenticated_file(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
        expected: os.stat_result,
        *,
        required_mount_id: int,
    ) -> tuple[int, str]:
        """Hash one stable regular file without materializing it in memory.

        Returns:
            The resulting ``tuple[int, str]``.

        """
        digest = hashlib.sha256()
        size = 0
        with FlextCliUtilitiesAtomicFileDescriptor.entry_descriptor(
            parent,
            path,
            FlextCliUtilitiesAtomicFileRead.READ_FLAGS,
        ) as descriptor:
            FlextCliUtilitiesAtomicTreeDescriptor.require_mount(
                path,
                required_mount_id,
                FlextCliUtilitiesAtomicTreeDescriptor.tree_mount_id(descriptor, path),
            )
            for chunk in _utilities.FlextCliUtilitiesAtomicFileRead.descriptor_chunks(
                descriptor, path, expected
            ):
                size += len(chunk)
                digest.update(chunk)
        _utilities.FlextCliUtilitiesAtomicFileState.assert_destination_unchanged(
            path,
            expected,
            parent=parent,
        )
        return size, digest.hexdigest()

    @staticmethod
    def tree_mount_id(descriptor: int, path: Path) -> int:
        """Return the host's descriptor-bound mount identity or fail closed.

        Returns:
            The host's descriptor-bound mount identity or fail closed.

        Raises:
            OSError: If ``platform_name != 'linux'``; or if ``len(values) != 1 or not
                values[0].isdecimal()``; or if ``value < 1``; or if a ``(OSError,
                UnicodeError)`` is caught.

        """
        platform_name = FlextCliUtilitiesAtomicTreeDescriptor._tree_runtime_platform()
        if platform_name == "darwin":
            return _utilities.FlextCliUtilitiesAtomicTreeDarwin.darwin_mount_id(
                descriptor,
                path,
            )
        if platform_name != "linux":
            message = "descriptor-bound mount identity is unsupported"
            raise OSError(errno.ENOTSUP, message, path)
        values: list[str]
        try:
            with (Path("/proc/self/fdinfo") / str(descriptor)).open(
                encoding="ascii",
            ) as stream:
                values = [
                    line.removeprefix("mnt_id:").strip()
                    for line in stream
                    if line.startswith("mnt_id:")
                ]
        except (OSError, UnicodeError) as exc:
            message = "descriptor-bound mount identity is unavailable"
            raise OSError(errno.ENOTSUP, message, path) from exc
        if len(values) != 1 or not values[0].isdecimal():
            message = "descriptor-bound mount identity is invalid"
            raise OSError(errno.EIO, message, path)
        value = int(values[0])
        if value < 1:
            message = "descriptor-bound mount identity must be positive"
            raise OSError(errno.EIO, message, path)
        return value

    @staticmethod
    def require_mount(path: Path, expected: int, observed: int) -> None:
        """Reject a mount transition before reading through the descriptor.

        Raises:
            OSError: If ``observed != expected``.

        """
        if observed != expected:
            message = f"atomic physical-tree entry crosses its parent mount: {path}"
            raise OSError(errno.EXDEV, message, path)

    @staticmethod
    def require_same_device(
        path: Path,
        parent: os.stat_result,
        observed: os.stat_result,
    ) -> None:
        """Reject a device transition before traversing or reading an entry.

        Raises:
            OSError: If ``observed.st_dev != parent.st_dev``.

        """
        if observed.st_dev != parent.st_dev:
            message = f"atomic physical-tree entry crosses its parent device: {path}"
            raise OSError(errno.EXDEV, message, path)

    @staticmethod
    def require_directory_state(
        descriptor: int,
        path: Path,
        expected: os.stat_result,
    ) -> None:
        """Require one directory FD to retain the complete observed state."""
        observed = os.fstat(descriptor)
        (_utilities.FlextCliUtilitiesAtomicFilePath).validate_directory_state(
            path, observed
        )
        if _utilities.FlextCliUtilitiesAtomicFileRead.state_key(
            observed,
        ) != _utilities.FlextCliUtilitiesAtomicFileRead.state_key(expected):
            FlextCliUtilitiesAtomicTreeDescriptor._raise_descriptor_changed(path)

    @staticmethod
    def require_entry_state(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
        expected: os.stat_result,
    ) -> None:
        """Require one parent-relative name to retain the complete observed state."""
        observed = FlextCliUtilitiesAtomicFileDescriptor.entry_stat(parent, path)
        if _utilities.FlextCliUtilitiesAtomicFileRead.state_key(
            observed,
        ) != _utilities.FlextCliUtilitiesAtomicFileRead.state_key(expected):
            FlextCliUtilitiesAtomicTreeDescriptor._raise_descriptor_changed(path)

    @staticmethod
    def listed_entry_key(state: os.stat_result) -> tuple[int, ...]:
        """Identify one immediate-namespace election without descending.

        A listed directory is elected by its physical identity (device, inode,
        mode, owner): its link count, size and timestamps describe its own
        children, which kernel filesystems such as ``/proc`` change on every
        process start. Identity-only is sufficient because the parent root's
        full state witnesses child replacement. Every other kind keeps the
        complete version key.

        Returns:
            The key one listing must observe unchanged for the entry.

        """
        if stat.S_ISDIR(state.st_mode):
            return (
                state.st_dev,
                state.st_ino,
                state.st_mode,
                state.st_uid,
                state.st_gid,
            )
        return _utilities.FlextCliUtilitiesAtomicFileRead.state_key(state)

    @staticmethod
    def require_listed_entry(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
        expected: os.stat_result,
    ) -> None:
        """Require one listed name to keep the election observed for it."""
        if FlextCliUtilitiesAtomicTreeDescriptor.listed_entry_key(
            FlextCliUtilitiesAtomicFileDescriptor.entry_stat(parent, path),
        ) != FlextCliUtilitiesAtomicTreeDescriptor.listed_entry_key(expected):
            FlextCliUtilitiesAtomicTreeDescriptor._raise_descriptor_changed(path)

    @staticmethod
    def _tree_runtime_platform() -> str:
        """Read the platform at invocation time for typed portable dispatch.

        Returns:
            The resulting ``str``.

        """
        return sys.platform

    @staticmethod
    def _raise_descriptor_changed(path: Path) -> Never:
        message = f"atomic physical-tree entry changed during authentication: {path}"
        raise OSError(errno.ESTALE, message, path)


__all__: list[str] = ["FlextCliUtilitiesAtomicTreeDescriptor"]
