"""Public lexical and physical path validation for atomic file owners.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
import os
import stat
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


class FlextCliUtilitiesAtomicFilePath:
    """Canonical namespace owner."""

    @staticmethod
    def validate_atomic_path(path: Path) -> Path:
        """Require one absolute, normalized file pathname without traversal.

        Returns:
            The resulting ``Path``.

        Raises:
            OSError: If ``not path.name``.

        """
        FlextCliUtilitiesAtomicFilePath.validate_directory_path(path)
        if not path.name:
            message = f"atomic file path cannot identify a filesystem root: {path}"
            raise OSError(errno.EINVAL, message, path)
        return path

    @staticmethod
    def validate_directory_path(path: Path) -> Path:
        """Require one absolute, normalized directory path without traversal.

        Returns:
            The resulting ``Path``.

        Raises:
            OSError: If the path is relative, traverses a parent, or differs
                from its normalized spelling.

        """
        pathname = os.fspath(path)
        normalized = os.path.normpath(pathname)
        if (
            not path.is_absolute()
            or ".." in path.parts
            or os.path.normcase(normalized) != os.path.normcase(pathname)
        ):
            message = f"atomic directory path is not absolute and normalized: {path}"
            raise OSError(errno.EINVAL, message, path)
        return path

    @staticmethod
    def resolve_parent_path(parent: Path) -> tuple[os.stat_result | None, Path]:
        """Return one physical parent state, or the first missing path component.

        Every present component is still required to be a non-aliased physical
        directory: an aliased component is a defect, never absence.

        Returns:
            One physical parent state, or the first missing path component.

        """
        FlextCliUtilitiesAtomicFilePath.validate_directory_path(parent)
        state: os.stat_result | None = None
        for component in (*reversed(parent.parents), parent):
            try:
                state = component.lstat()
            except FileNotFoundError:
                return None, component
            FlextCliUtilitiesAtomicFilePath.validate_directory_state(component, state)
        if state is None:
            return None, parent
        return state, parent

    @staticmethod
    def validate_directory_state(path: Path, state: os.stat_result) -> None:
        """Require one non-reparse physical directory state.

        Raises:
            NotADirectoryError: If ``not stat.S_ISDIR(state.st_mode) or
                reparse_point(state)``.

        """
        if not stat.S_ISDIR(
            state.st_mode,
        ) or FlextCliUtilitiesAtomicFilePath.reparse_point(state):
            message = f"atomic destination parent is not a real directory: {path}"
            raise NotADirectoryError(errno.ENOTDIR, message, path)

    @staticmethod
    def require_identity(
        path: Path,
        state: os.stat_result | None,
        expected: tuple[int, int] | None,
        *,
        subject: str,
    ) -> None:
        """Require one observed entry to retain its caller-owned identity.

        Raises:
            OSError: If the observed device and inode differ from ``expected``.

        """
        observed = (
            None
            if state is None
            else FlextCliUtilitiesAtomicFilePath.path_identity(state)
        )
        if observed != expected:
            message = f"atomic {subject} physical identity changed: {path}"
            raise OSError(errno.ESTALE, message, path)

    @staticmethod
    def path_identity(state: os.stat_result) -> tuple[int, int]:
        """Return the physical device and inode identity of one filesystem object.

        Returns:
            The physical device and inode identity of one filesystem object.

        """
        return (state.st_dev, state.st_ino)

    @staticmethod
    def reparse_point(state: os.stat_result) -> bool:
        """Identify Windows reparse-point aliases without platform branching.

        Returns:
            The resulting ``bool``.

        """
        attributes = getattr(state, "st_file_attributes", 0)
        marker = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
        reparse_tag = getattr(state, "st_reparse_tag", None)
        return bool(attributes & marker) or reparse_tag not in {None, 0}


__all__: list[str] = ["FlextCliUtilitiesAtomicFilePath"]
