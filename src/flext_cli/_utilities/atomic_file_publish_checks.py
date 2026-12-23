"""Public physical identity and publication-result checks for staged files.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
import hashlib
import os
from typing import TYPE_CHECKING

import flext_cli
from flext_cli import _utilities
from flext_cli._utilities import (
    FlextCliUtilitiesAtomicFileDescriptor,
    FlextCliUtilitiesAtomicFileRead,
)

if TYPE_CHECKING:
    from pathlib import Path

    from flext_cli import p


class FlextCliUtilitiesAtomicFilePublishChecks:
    """Canonical namespace owner."""

    @staticmethod
    def validate_identity(path: Path, value: tuple[int, int], *, label: str) -> None:
        """Require one strict non-negative device and inode pair.

        Raises:
            OSError: If ``len(value) != c.Cli.IDENTITY_COMPONENT_COUNT or
            any((isinstance(item, bool) for item in value)) or any((item < 0 for item in
            value))``.

        """
        if (
            len(value) != flext_cli.c.Cli.IDENTITY_COMPONENT_COUNT
            or any(isinstance(item, bool) for item in value)
            or any(item < 0 for item in value)
        ):
            message = f"{label} must be a non-negative device and inode pair"
            raise OSError(errno.EINVAL, message, path)

    @staticmethod
    def require_distinct_inode(
        destination: Path,
        destination_state: os.stat_result | None,
        staged_identity: tuple[int, int],
    ) -> None:
        """Reject lexical aliases that identify the same physical file.

        Raises:
            OSError: If ``destination_state is not None and
                file_path.path_identity(destination_state) == staged_identity``.

        """
        if (
            destination_state is not None
            and (_utilities.FlextCliUtilitiesAtomicFilePath).path_identity(
                destination_state
            )
            == staged_identity
        ):
            message = "staged file and atomic destination share one inode"
            raise OSError(errno.EINVAL, message, destination)

    @staticmethod
    def validate_devices(
        destination: Path,
        destination_parent: (FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor),
        staged_parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        staged: p.Cli.ObservedFile,
    ) -> None:
        """Require the pinned rename parents to occupy one filesystem.

        OverlayFS files may expose backing-layer devices independently of
        their parent directories. File identities remain separately verified.

        Raises:
            OSError: If the source and destination parent devices differ.

        """
        device = destination_parent.state.st_dev
        if staged_parent.state.st_dev != device:
            message = (
                f"atomic staged and destination parents span filesystems: {staged.path}"
            )
            raise OSError(errno.EXDEV, message, destination)

    @staticmethod
    def validate_publication(
        destination_parent: (FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor),
        destination: Path,
        staged_parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        staged: p.Cli.StagedFile | flext_cli.m.Cli.AtomicFileReceipt,
    ) -> os.stat_result:
        """Prove replacement consumed the staged name and retained its exact state.

        Returns:
            The resulting ``os.stat_result``.

        Raises:
            OSError: If the staged name remains, or the published identity, bytes or
                mode differ from the captured staging context.

        """
        if (
            _utilities.FlextCliUtilitiesAtomicFileState.file_destination_state(
                staged.path,
                parent=staged_parent,
            )
            is not None
        ):
            message = (
                f"atomic staged file still exists after publication: {staged.path}"
            )
            raise OSError(errno.ESTALE, message, staged.path)
        published = _utilities.FlextCliUtilitiesAtomicFileState.file_destination_state(
            destination,
            parent=destination_parent,
        )
        staged_identity = (
            (staged.device, staged.inode)
            if isinstance(staged, flext_cli.m.Cli.AtomicFileReceipt)
            else staged.identity
        )
        if (
            published is None
            or _utilities.FlextCliUtilitiesAtomicFilePath.path_identity(published)
            != staged_identity
        ):
            message = f"published atomic file has another identity: {destination}"
            raise OSError(errno.ESTALE, message, destination)
        FlextCliUtilitiesAtomicFilePublishChecks.validate_version(
            destination_parent,
            destination,
            published,
            (
                staged
                if isinstance(staged, flext_cli.m.Cli.AtomicFileReceipt)
                else staged.content,
                staged.mode,
            ),
        )
        return published

    @staticmethod
    def validate_version(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
        state: os.stat_result | None,
        version: tuple[bytes | flext_cli.m.Cli.AtomicFileReceipt | None, int | None],
    ) -> None:
        """Authenticate one entry's exact payload and then its exact mode."""
        payload, mode = version
        FlextCliUtilitiesAtomicFilePublishChecks.validate_payload(
            parent, path, state, payload
        )
        (_utilities.FlextCliUtilitiesAtomicFileMode).validate_mode_precondition(
            path, state, mode
        )

    @staticmethod
    def validate_payload(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
        state: os.stat_result | None,
        expected: bytes | flext_cli.m.Cli.AtomicFileReceipt | None,
    ) -> None:
        """Authenticate either exact owned bytes or a streamed content receipt.

        Raises:
            OSError: If the receipt size or content bytes differ from the state.

        """
        if not isinstance(expected, flext_cli.m.Cli.AtomicFileReceipt):
            _utilities.FlextCliUtilitiesAtomicFileState.validate_precondition(
                path, state, expected, parent=parent
            )
            return
        if state is None or state.st_size != expected.size:
            message = f"atomic receipt size differs: {path}"
            raise OSError(errno.ESTALE, message, path)
        with FlextCliUtilitiesAtomicFileDescriptor.entry_descriptor(
            parent, path, FlextCliUtilitiesAtomicFileRead.READ_FLAGS
        ) as descriptor:
            digest = hashlib.sha256()
            for chunk in _utilities.FlextCliUtilitiesAtomicFileRead.descriptor_chunks(
                descriptor, path, state
            ):
                digest.update(chunk)
            if digest.hexdigest() != expected.sha256:
                message = f"atomic receipt bytes differ: {path}"
                raise OSError(errno.ESTALE, message, path)
        _utilities.FlextCliUtilitiesAtomicFileState.assert_destination_unchanged(
            path, state, parent=parent
        )


__all__: list[str] = ["FlextCliUtilitiesAtomicFilePublishChecks"]
