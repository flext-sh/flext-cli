"""Public descriptor-authenticated snapshots composed from atomic file-state owners.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
import hashlib
import os
import stat
from collections.abc import Generator
from contextlib import contextmanager
from typing import TYPE_CHECKING

import flext_cli
from flext_cli import _utilities, p
from flext_cli._utilities import FlextCliUtilitiesAtomicFileRead

if TYPE_CHECKING:
    from pathlib import Path


class FlextCliUtilitiesAtomicFileSnapshot:
    """Canonical namespace owner."""

    @staticmethod
    def read_receipt(
        path: Path,
        *,
        required: bool,
        owner_uid: int | None = None,
        max_bytes: int | None = None,
    ) -> p.Cli.AtomicFileReceipt:
        """Measure exact bytes once while retaining descriptor and parent identity.

        Returns:
            The receipt of the authenticated bytes, reduced to parent and path
            identity when the read resolves to exact absence.

        """
        with _utilities.FlextCliUtilitiesAtomicFileState.authenticated_entry(
            path, required=required, owner_uid=owner_uid, max_bytes=max_bytes
        ) as (parent, state):
            if parent is None or state is None:
                return flext_cli.m.Cli.AtomicFileReceipt(
                    path=path,
                    parent_device=None if parent is None else parent.state.st_dev,
                    parent_inode=None if parent is None else parent.state.st_ino,
                )
            with _utilities.FlextCliUtilitiesAtomicFileDescriptor.entry_descriptor(
                parent, path, FlextCliUtilitiesAtomicFileRead.READ_FLAGS
            ) as descriptor:
                digest = hashlib.sha256()
                size = 0
                for chunk in (
                    _utilities.FlextCliUtilitiesAtomicFileRead
                ).descriptor_chunks(descriptor, path, state):
                    digest.update(chunk)
                    size += len(chunk)
                return flext_cli.m.Cli.AtomicFileReceipt(
                    path=path,
                    parent_device=parent.state.st_dev,
                    parent_inode=parent.state.st_ino,
                    mode=stat.S_IMODE(state.st_mode),
                    device=state.st_dev,
                    inode=state.st_ino,
                    link_count=state.st_nlink,
                    file_attributes=getattr(state, "st_file_attributes", None),
                    reparse_tag=getattr(state, "st_reparse_tag", None),
                    size=size,
                    sha256=digest.hexdigest(),
                    version_key=(_utilities.FlextCliUtilitiesAtomicFileRead).state_key(
                        state
                    ),
                )

    @staticmethod
    @contextmanager
    def receipt_reader(
        receipt: p.Cli.AtomicFileReceipt,
    ) -> Generator[p.Cli.AtomicFileReader]:
        """Authenticate a receipt once and retain one descriptor for all ranges.

        Yields:
            The reader bound to the retained descriptor of the authenticated
            version.

        Raises:
            FileNotFoundError: If the receipt file is absent.

        """
        with _utilities.FlextCliUtilitiesAtomicFileState.authenticated_entry(
            receipt.path, required=True
        ) as (parent, state):
            if parent is None or state is None:
                raise FileNotFoundError(
                    errno.ENOENT, "missing receipt file", receipt.path
                )
            (_utilities.FlextCliUtilitiesAtomicFileModel).require_parent(
                receipt, parent.state
            )
            # The receipt is matched by content identity; its digest is
            # re-checked below. Once opened, the read is held to the exact
            # version it opened (aihub-vkb1j.25).
            current = _utilities.FlextCliUtilitiesAtomicFileRead.state_key(state)
            if (
                receipt.version_key is None
                or (_utilities.FlextCliUtilitiesAtomicFileRead).content_key(
                    receipt.version_key
                )
                != _utilities.FlextCliUtilitiesAtomicFileRead.content_key(current)
                or receipt.size != state.st_size
            ):
                _utilities.FlextCliUtilitiesAtomicFileRead.raise_changed(
                    receipt.path, receipt.version_key, current
                )
            with _utilities.FlextCliUtilitiesAtomicFileDescriptor.entry_descriptor(
                parent,
                receipt.path,
                FlextCliUtilitiesAtomicFileRead.READ_FLAGS,
            ) as descriptor:
                digest = hashlib.sha256()
                for chunk in (
                    _utilities.FlextCliUtilitiesAtomicFileRead
                ).descriptor_chunks(descriptor, receipt.path, state):
                    digest.update(chunk)
                if digest.hexdigest() != receipt.sha256:
                    (_utilities.FlextCliUtilitiesAtomicFileRead).raise_changed(
                        receipt.path
                    )
                reader = _utilities.FlextCliUtilitiesAtomicFileRead.Reader(
                    descriptor, receipt.path, state
                )
                try:
                    yield reader
                    after = _utilities.FlextCliUtilitiesAtomicFileRead.state_key(
                        os.fstat(descriptor)
                    )
                    if after != current:
                        _utilities.FlextCliUtilitiesAtomicFileRead.raise_changed(
                            receipt.path, current, after
                        )
                finally:
                    reader.descriptor = -1


__all__: list[str] = ["FlextCliUtilitiesAtomicFileSnapshot"]
