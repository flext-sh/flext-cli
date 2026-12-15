"""Descriptor-authenticated physical inventory of directories and trees.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
import os
import stat
from collections.abc import Generator
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Literal

import flext_cli
from flext_cli import _utilities, p
from flext_cli._utilities import FlextCliUtilitiesAtomicFileDescriptor

if TYPE_CHECKING:
    from collections.abc import Mapping, MutableMapping
    from typing import Never


class FlextCliUtilitiesAtomicTreePhysical:
    """Inventory one physical directory or tree through retained descriptors."""

    _DIRECTORY_FLAGS = (
        os.O_RDONLY
        | getattr(os, "O_DIRECTORY", 0)
        | getattr(os, "O_CLOEXEC", 0)
        | getattr(os, "O_BINARY", 0)
    )

    @classmethod
    def _observe_physical_directory(
        cls,
        observations: MutableMapping[Path, p.Cli.AtomicDirectoryInventory],
        root_path: Path,
    ) -> p.Cli.AtomicDirectoryInventory:
        """Return one boundary-scoped native observation of a physical directory.

        The first request inside a verification boundary takes the fresh native
        inventory; later requests for the same path in that boundary reuse that
        one observation. The store is owned by the caller and never outlives the
        boundary, so no receipt is replayed across boundaries.

        Returns:
            The boundary-scoped native observation of the directory.

        """
        observed = observations.get(root_path)
        if observed is None:
            observed = cls.inventory_physical_directory(root_path)
            observations[root_path] = observed
        return observed

    @staticmethod
    def inventory_physical_directory(root_path: Path) -> p.Cli.AtomicDirectoryInventory:
        """Capture immediate elections without descending or hashing child payloads.

        Returns:
            The inventory of the immediate child names with their
            authenticated kinds and version keys.

        """
        with FlextCliUtilitiesAtomicTreePhysical._opened_root(root_path) as (
            root,
            parent,
        ):
            names = FlextCliUtilitiesAtomicTreePhysical._directory_names(
                parent.descriptor
            )
            entries: list[p.Cli.AtomicDirectoryName] = []
            for name in names:
                path = root.path / name
                child = FlextCliUtilitiesAtomicFileDescriptor.entry_stat(parent, path)
                kind: Literal["directory", "file", "symlink", "other"]
                if stat.S_ISDIR(child.st_mode):
                    kind = "directory"
                elif stat.S_ISREG(child.st_mode):
                    kind = "file"
                elif stat.S_ISLNK(child.st_mode):
                    kind = "symlink"
                else:
                    kind = "other"
                entries.append(
                    flext_cli.m.Cli.AtomicDirectoryName(
                        name=name,
                        kind=kind,
                        version_key=(
                            _utilities.FlextCliUtilitiesAtomicTreeDescriptor
                        ).listed_entry_key(child),
                        link_target=os.readlink(name, dir_fd=parent.descriptor)
                        if kind == "symlink"
                        else None,
                    )
                )
                _utilities.FlextCliUtilitiesAtomicTreeDescriptor.require_listed_entry(
                    parent, path, child
                )
            if names != FlextCliUtilitiesAtomicTreePhysical._directory_names(
                parent.descriptor
            ):
                FlextCliUtilitiesAtomicTreePhysical._raise_inventory_changed(root.path)
        return flext_cli.m.Cli.AtomicDirectoryInventory.model_validate({
            "root": root,
            "entries": tuple(entries),
        })

    @staticmethod
    def inventory_physical_tree(
        root_path: Path,
        reference: p.Cli.AtomicPhysicalTreeManifest | None = None,
    ) -> p.Cli.AtomicPhysicalTreeManifest:
        """Inventory one exact tree through non-aliased directory descriptors.

        The shared root acquisition rejects a missing physical-tree root with
        ``FileNotFoundError`` before any descendant is read.

        A ``reference`` manifest is a previously proven inventory of the same
        tree. A regular file whose authenticated version identity (device,
        inode, size, mode, owner, link count, mtime and ctime, the same fields
        ``state_key`` treats as one file version) is unchanged keeps the digest
        the reference proved instead of being read again. Every other file, and
        every file absent from the reference, is hashed; the walk and all
        descriptor guards are unchanged.

        Returns:
            The resulting ``m.Cli.AtomicPhysicalTreeManifest``.

        """
        root_path = (_utilities.FlextCliUtilitiesAtomicFilePath).validate_atomic_path(
            root_path
        )
        with FlextCliUtilitiesAtomicTreePhysical._opened_root(root_path) as (
            root,
            parent,
        ):
            return FlextCliUtilitiesAtomicTreePhysical._inventory_opened_tree(
                root, parent, reference
            )

    @classmethod
    @contextmanager
    def retained_physical_tree(
        cls,
        root_path: Path,
    ) -> Generator[tuple[p.Cli.AtomicPhysicalTreeManifest, int]]:
        """Inventory every byte and retain the exact audited root for a consumer.

        Yields:
            The inventory and its open directory descriptor after rechecking
            the original root and its lineage.

        """
        root_path = (_utilities.FlextCliUtilitiesAtomicFilePath).validate_atomic_path(
            root_path
        )
        with ExitStack() as retained:
            with cls._opened_root(root_path) as (root, parent):
                inventory = cls._inventory_opened_tree(root, parent, None)
                descriptor = os.dup(parent.descriptor)
                retained.callback(os.close, descriptor)
            yield inventory, descriptor

    @classmethod
    def _inventory_opened_tree(
        cls,
        root: p.Cli.AtomicPhysicalTreeEntry,
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        reference: p.Cli.AtomicPhysicalTreeManifest | None,
    ) -> p.Cli.AtomicPhysicalTreeManifest:
        entries: list[p.Cli.AtomicPhysicalTreeEntry] = []
        proven = (
            cls._proven_files(root.path, reference) if reference is not None else {}
        )
        _utilities.FlextCliUtilitiesAtomicTreeDescriptor.require_same_device(
            root.path, os.fstat(parent.lineage[-1]), parent.state
        )
        _utilities.FlextCliUtilitiesAtomicTreeDescriptor.require_mount(
            root.path, root.parent_mount_id, root.mount_id
        )
        cls._inventory_directory(
            parent, root.mount_id, entries, {(root.device, root.inode)}, proven
        )
        cls._require_contained_hard_links(entries)
        return flext_cli.m.Cli.AtomicPhysicalTreeManifest(
            root=root,
            entries=tuple(sorted(entries, key=cls._entry_path_key)),
        )

    @staticmethod
    def _require_contained_hard_links(
        entries: list[p.Cli.AtomicPhysicalTreeEntry],
    ) -> None:
        """Refuse hard links only when a name falls outside the inventoried tree.

        Cleanup authority is per pathname: pruning this tree may claim an inode
        only when every physical name sharing it lives inside the tree.

        Raises:
            OSError: When an inode has another physical name outside the tree.

        """
        names: dict[tuple[int, int], list[Path]] = {}
        counts: dict[tuple[int, int], int] = {}
        for entry in entries:
            if entry.kind != "file" or entry.link_count <= 1:
                continue
            identity = (entry.device, entry.inode)
            names.setdefault(identity, []).append(entry.path)
            counts[identity] = entry.link_count
        for identity, paths in names.items():
            count = counts[identity]
            if len(paths) == count:
                continue
            device, inode = identity
            message = (
                f"cleanup authority refused: {paths[0]} has {count} hard"
                " links (another physical name owns the same inode); "
                f"device={device} inode={inode}"
            )
            raise OSError(errno.EMLINK, message, paths[0])

    @staticmethod
    @contextmanager
    def _opened_root(
        root_path: Path,
    ) -> Generator[
        tuple[
            p.Cli.AtomicPhysicalTreeEntry,
            FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        ]
    ]:
        """Retain one shared root acquisition for shallow and recursive inventories.

        Yields:
            The authenticated root entry and its retained parent descriptor
            for the duration of the inventory.

        """
        root_path = (
            _utilities.FlextCliUtilitiesAtomicFilePath
        ).validate_directory_path(root_path)
        (
            _utilities.FlextCliUtilitiesAtomicDirectoryDescriptor
        ).require_read_capabilities(root_path)
        with _utilities.FlextCliUtilitiesAtomicParentDescriptor.physical_directory(
            root_path,
        ) as opened:
            parent_descriptor = (
                opened.lineage[-1] if opened.lineage else opened.descriptor
            )
            parent_state = os.fstat(parent_descriptor)
            parent_mount_id = (
                _utilities.FlextCliUtilitiesAtomicTreeDescriptor
            ).tree_mount_id(
                parent_descriptor,
                root_path.parent,
            )
            root_mount_id = (
                _utilities.FlextCliUtilitiesAtomicTreeDescriptor
            ).tree_mount_id(
                opened.descriptor,
                root_path,
            )
            root = FlextCliUtilitiesAtomicTreePhysical._entry(
                root_path,
                parent_state,
                opened.state,
                flext_cli.m.Cli.TreeEntryDetails(
                    kind="directory",
                    parent_mount_id=parent_mount_id,
                    mount_id=root_mount_id,
                ),
            )
            root_parent = FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor(
                root_path,
                opened.descriptor,
                opened.state,
                opened.ancestry,
                opened.lineage,
            )

            def recheck() -> None:
                (
                    _utilities.FlextCliUtilitiesAtomicTreeDescriptor
                ).require_directory_state(
                    opened.descriptor,
                    root_path,
                    opened.state,
                )
                FlextCliUtilitiesAtomicFileDescriptor.assert_parent_unchanged(
                    root_parent
                )

            try:
                yield root, root_parent
            except BaseException as exc:
                (
                    _utilities.FlextCliUtilitiesAtomicParentFailure
                ).preserve_recheck_failure(root_path, exc, recheck)
                raise
            recheck()

    @staticmethod
    def _inventory_directory(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        parent_mount_id: int,
        entries: list[p.Cli.AtomicPhysicalTreeEntry],
        directory_identities: set[tuple[int, int]],
        proven: Mapping[Path, p.Cli.AtomicPhysicalTreeEntry],
    ) -> None:
        _utilities.FlextCliUtilitiesAtomicTreeDescriptor.require_directory_state(
            parent.descriptor,
            parent.path,
            parent.state,
        )
        names = FlextCliUtilitiesAtomicTreePhysical._directory_names(parent.descriptor)
        for name in names:
            path = parent.path / name
            observed = FlextCliUtilitiesAtomicFileDescriptor.entry_stat(parent, path)
            if stat.S_ISDIR(observed.st_mode):
                (_utilities.FlextCliUtilitiesAtomicFilePath).validate_directory_state(
                    path, observed
                )
                _utilities.FlextCliUtilitiesAtomicTreeDescriptor.require_same_device(
                    path,
                    parent.state,
                    observed,
                )
                identity = (_utilities.FlextCliUtilitiesAtomicFilePath).path_identity(
                    observed
                )
                if identity in directory_identities:
                    message = f"atomic physical-tree directory identity repeats: {path}"
                    raise OSError(errno.ELOOP, message, path)
                with FlextCliUtilitiesAtomicFileDescriptor.entry_descriptor(
                    parent,
                    path,
                    FlextCliUtilitiesAtomicTreePhysical._DIRECTORY_FLAGS,
                ) as descriptor:
                    (
                        _utilities.FlextCliUtilitiesAtomicTreeDescriptor
                    ).require_directory_state(
                        descriptor,
                        path,
                        observed,
                    )
                    mount_id = (
                        _utilities.FlextCliUtilitiesAtomicTreeDescriptor
                    ).tree_mount_id(
                        descriptor,
                        path,
                    )
                    _utilities.FlextCliUtilitiesAtomicTreeDescriptor.require_mount(
                        path,
                        parent_mount_id,
                        mount_id,
                    )
                    directory_identities.add(identity)
                    entries.append(
                        FlextCliUtilitiesAtomicTreePhysical._entry(
                            path,
                            parent.state,
                            observed,
                            flext_cli.m.Cli.TreeEntryDetails(
                                kind="directory",
                                parent_mount_id=parent_mount_id,
                                mount_id=mount_id,
                            ),
                        ),
                    )
                    child_parent = (
                        FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor(
                            path,
                            descriptor,
                            observed,
                            (
                                *parent.ancestry,
                                (
                                    _utilities.FlextCliUtilitiesAtomicFilePath
                                ).path_identity(observed),
                            ),
                            (*parent.lineage, parent.descriptor),
                        )
                    )
                    FlextCliUtilitiesAtomicTreePhysical._inventory_directory(
                        child_parent,
                        mount_id,
                        entries,
                        directory_identities,
                        proven,
                    )
                    (
                        _utilities.FlextCliUtilitiesAtomicTreeDescriptor
                    ).require_directory_state(
                        descriptor,
                        path,
                        observed,
                    )
                _utilities.FlextCliUtilitiesAtomicTreeDescriptor.require_entry_state(
                    parent,
                    path,
                    observed,
                )
            elif stat.S_ISREG(observed.st_mode):
                authenticated = (
                    _utilities.FlextCliUtilitiesAtomicFileState
                ).file_destination_state(
                    path,
                    parent=parent,
                )
                if authenticated is None:
                    FlextCliUtilitiesAtomicTreePhysical._raise_inventory_changed(path)
                _utilities.FlextCliUtilitiesAtomicTreeDescriptor.require_same_device(
                    path,
                    parent.state,
                    authenticated,
                )
                size, digest = FlextCliUtilitiesAtomicTreePhysical._file_digest(
                    parent,
                    path,
                    authenticated,
                    parent_mount_id,
                    proven.get(path),
                )
                entries.append(
                    FlextCliUtilitiesAtomicTreePhysical._entry(
                        path,
                        parent.state,
                        authenticated,
                        flext_cli.m.Cli.TreeEntryDetails(
                            kind="file",
                            parent_mount_id=parent_mount_id,
                            size=size,
                            digest=digest,
                            mount_id=parent_mount_id,
                        ),
                    ),
                )
            elif stat.S_ISLNK(observed.st_mode):
                target = os.readlink(name, dir_fd=parent.descriptor)
                if not target:
                    FlextCliUtilitiesAtomicTreePhysical._raise_inventory_changed(path)
                _utilities.FlextCliUtilitiesAtomicTreeDescriptor.require_entry_state(
                    parent,
                    path,
                    observed,
                )
                _utilities.FlextCliUtilitiesAtomicTreeDescriptor.require_same_device(
                    path,
                    parent.state,
                    observed,
                )
                entries.append(
                    FlextCliUtilitiesAtomicTreePhysical._entry(
                        path,
                        parent.state,
                        observed,
                        flext_cli.m.Cli.TreeEntryDetails(
                            kind="symlink",
                            parent_mount_id=parent_mount_id,
                            mount_id=parent_mount_id,
                            link_target=target,
                        ),
                    ),
                )
            else:
                message = (
                    f"atomic physical-tree entry is not regular or a directory: {path}"
                )
                raise OSError(errno.EINVAL, message, path)
        if (
            FlextCliUtilitiesAtomicTreePhysical._directory_names(parent.descriptor)
            != names
        ):
            FlextCliUtilitiesAtomicTreePhysical._raise_inventory_changed(parent.path)
        _utilities.FlextCliUtilitiesAtomicTreeDescriptor.require_directory_state(
            parent.descriptor,
            parent.path,
            parent.state,
        )

    @staticmethod
    def _proven_files(
        root_path: Path,
        reference: p.Cli.AtomicPhysicalTreeManifest,
    ) -> dict[Path, p.Cli.AtomicPhysicalTreeEntry]:
        """Rebase the reference's file entries onto ``root_path`` in one pass.

        ``Path.relative_to`` walks every ancestor of its path, so rebasing a
        large reference entry by entry dominated a reused inventory. The
        reference root prefix is derived once and each entry's suffix is
        sliced; an entry the prefix does not cover still rebases through
        ``relative_to`` with its original failure.

        Returns:
            Each reference file entry keyed by its path under ``root_path``.

        """
        reference_root = reference.root.path
        prefix = str(reference_root).rstrip(os.sep) + os.sep
        proven: dict[Path, p.Cli.AtomicPhysicalTreeEntry] = {}
        for entry in reference.entries:
            if entry.kind != "file":
                continue
            path = str(entry.path)
            proven[
                root_path / path[len(prefix) :]
                if path.startswith(prefix)
                else root_path / entry.path.relative_to(reference_root)
            ] = entry
        return proven

    @staticmethod
    def _file_digest(
        parent: FlextCliUtilitiesAtomicFileDescriptor.ParentDescriptor,
        path: Path,
        authenticated: os.stat_result,
        mount_id: int,
        prior: p.Cli.AtomicPhysicalTreeEntry | None,
    ) -> tuple[int, str]:
        """Reuse a proven digest for an unchanged inode, or hash the file.

        Returns:
            The file size and SHA-256 digest.

        """
        if (
            prior is not None
            and prior.size is not None
            and prior.sha256 is not None
            and (
                prior.device,
                prior.inode,
                prior.size,
                prior.mode,
                prior.uid,
                prior.gid,
                prior.link_count,
                prior.mtime_ns,
                prior.ctime_ns,
            )
            == (
                authenticated.st_dev,
                authenticated.st_ino,
                authenticated.st_size,
                stat.S_IMODE(authenticated.st_mode),
                authenticated.st_uid,
                authenticated.st_gid,
                authenticated.st_nlink,
                authenticated.st_mtime_ns,
                authenticated.st_ctime_ns,
            )
        ):
            return prior.size, prior.sha256
        return (
            _utilities.FlextCliUtilitiesAtomicTreeDescriptor
        ).measure_authenticated_file(
            parent,
            path,
            authenticated,
            required_mount_id=mount_id,
        )

    @staticmethod
    def _entry(
        path: Path,
        parent: os.stat_result,
        observed: os.stat_result,
        details: p.Cli.TreeEntryDetails,
    ) -> p.Cli.AtomicPhysicalTreeEntry:
        return flext_cli.m.Cli.AtomicPhysicalTreeEntry(
            path=path,
            kind=details.kind,
            parent_device=parent.st_dev,
            parent_inode=parent.st_ino,
            parent_mount_id=details.parent_mount_id,
            mode=stat.S_IMODE(observed.st_mode),
            device=observed.st_dev,
            inode=observed.st_ino,
            mount_id=details.mount_id,
            link_count=observed.st_nlink,
            uid=observed.st_uid,
            gid=observed.st_gid,
            mtime_ns=observed.st_mtime_ns,
            ctime_ns=observed.st_ctime_ns,
            file_attributes=getattr(observed, "st_file_attributes", None),
            reparse_tag=getattr(observed, "st_reparse_tag", None),
            size=details.size,
            sha256=details.digest,
            link_target=details.link_target,
        )

    @staticmethod
    def _directory_names(descriptor: int) -> tuple[str, ...]:
        """Enumerate names through the authenticated directory descriptor.

        Returns:
            The resulting ``tuple[str, ...],``.

        """
        with os.scandir(descriptor) as entries:
            return tuple(sorted(entry.name for entry in entries))

    @staticmethod
    def _entry_path_key(entry: p.Cli.AtomicPhysicalTreeEntry) -> str:
        """Return the deterministic lexical manifest key.

        Returns:
            The deterministic lexical manifest key.

        """
        return entry.path.as_posix()

    @staticmethod
    def _raise_inventory_changed(path: Path) -> Never:
        message = f"atomic physical-tree entry changed during inventory: {path}"
        raise OSError(errno.ESTALE, message, path)


__all__: list[str] = ["FlextCliUtilitiesAtomicTreePhysical"]
