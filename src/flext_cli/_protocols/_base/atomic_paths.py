# AUTO-GENERATED FILE — Regenerate with: make check
"""Source-derived structural model contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_protocols/_base/atomic_paths
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path
from typing import Protocol, runtime_checkable

from flext_core import FlextProtocols


class FlextCliProtocolsBaseAtomicPaths:
    """Own the structural contracts declared by its model source."""

    @runtime_checkable
    class AtomicPhysicalIdentity(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def path(self) -> Path:
            """Absolute leaf path."""
            ...

        @property
        def parent_device(self) -> int | None:
            """Physical parent device, or None when the chain is absent."""
            ...

        @property
        def parent_inode(self) -> int | None:
            """Physical parent inode, or None when the chain is absent."""
            ...

        @property
        def mode(self) -> int | None:
            """Exact permission bits, or None when absent."""
            ...

        @property
        def device(self) -> int | None:
            """Physical device, or None when absent."""
            ...

        @property
        def inode(self) -> int | None:
            """Physical inode, or None when absent."""
            ...

        @property
        def link_count(self) -> int | None:
            """Observed link count (>= 1), or None when absent."""
            ...

        @property
        def file_attributes(self) -> int | None:
            """Host file attributes when available."""
            ...

        @property
        def reparse_tag(self) -> int | None:
            """Host reparse tag when available."""
            ...

    @runtime_checkable
    class AtomicFileIdentity(AtomicPhysicalIdentity, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def link_count(self) -> int | None:
            """Observed link count, including zero for bound snapshots."""
            ...

    @runtime_checkable
    class AtomicFileState(AtomicFileIdentity, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def content(self) -> bytes | None:
            """Exact bytes, or None when absent."""
            ...

    @runtime_checkable
    class AtomicFileReceipt(AtomicFileIdentity, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def size(self) -> int | None:
            """Exact byte length."""
            ...

        @property
        def sha256(self) -> str | None:
            """Digest of the complete authenticated descriptor."""
            ...

        @property
        def version_key(self) -> tuple[int, ...] | None:
            """Native descriptor version used for guarded reads."""
            ...

    @runtime_checkable
    class AtomicDirectoryState(AtomicPhysicalIdentity, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def exists(self) -> bool:
            """Whether the directory exists."""
            ...


__all__: list[str] = [
    "FlextCliProtocolsBaseAtomicPaths",
]
