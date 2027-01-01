# AUTO-GENERATED FILE — Regenerate with: make check
"""Source-derived structural model contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_protocols/atomic_publication
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import TYPE_CHECKING, Literal, Protocol, runtime_checkable

from flext_core import FlextProtocols

if TYPE_CHECKING:
    from flext_cli import c
    from flext_cli._protocols._base import FlextCliProtocolsBaseAtomicPaths


class FlextCliProtocolsAtomicPublication:
    """Own the structural contracts declared by its model source."""

    @runtime_checkable
    class StagedFile(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def path(self) -> Path:
            """Exact pathname of the staged file."""
            ...

        @property
        def content(self) -> bytes:
            """Authenticated staged file bytes."""
            ...

        @property
        def mode(self) -> int:
            """Native permission mode of the staged file."""
            ...

        @property
        def identity(self) -> tuple[int, int]:
            """Captured device and inode identity of the staged file."""
            ...

    @runtime_checkable
    class ObservedFile(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def path(self) -> Path:
            """Pathname of the observed file entry."""
            ...

        @property
        def state(self) -> os.stat_result:
            """Unchanged native stat observation of the file entry."""
            ...

    @runtime_checkable
    class PhysicalDirectory(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def path(self) -> Path:
            """Lexical pathname the descriptor opened."""
            ...

        @property
        def descriptor(self) -> int:
            """Open descriptor of the directory."""
            ...

        @property
        def state(self) -> os.stat_result:
            """Native stat observation taken when the directory opened."""
            ...

        @property
        def ancestry(self) -> tuple[tuple[int, int], ...]:
            """Device and inode of each component, root first."""
            ...

        @property
        def lineage(self) -> tuple[int, ...]:
            """Open descriptor of each proper ancestor, root first."""
            ...

    @runtime_checkable
    class AtomicWriteOptions(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def expected_state(
            self,
        ) -> FlextCliProtocolsBaseAtomicPaths.AtomicFileState | None:
            """Complete physical precondition, or None for none."""
            ...

        @property
        def permission_mode(self) -> int | None:
            """Permission mode to publish, or None to keep the current one."""
            ...

        @property
        def durability(self) -> c.Cli.WriteDurability:
            """Whether staged inode and parent directory are synced."""
            ...

        @property
        def owner_uid(self) -> int | None:
            """Required owner uid of the parent and published file."""
            ...

    @runtime_checkable
    class TreeEntryDetails(FlextProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""

        @property
        def kind(self) -> Literal["directory", "file", "symlink"]:
            """Measured filesystem kind of the tree entry."""
            ...

        @property
        def parent_mount_id(self) -> int:
            """Mount identity of the parent entry."""
            ...

        @property
        def mount_id(self) -> int:
            """Mount identity of the tree entry."""
            ...

        @property
        def size(self) -> int | None:
            """Measured file byte size."""
            ...

        @property
        def digest(self) -> str | None:
            """Authenticated content digest for a regular file."""
            ...

        @property
        def link_target(self) -> str | None:
            """Literal target of a symbolic link entry."""
            ...


__all__: list[str] = [
    "FlextCliProtocolsAtomicPublication",
]
