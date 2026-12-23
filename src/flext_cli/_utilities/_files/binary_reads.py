"""Generic filesystem helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import csv
import errno
import hashlib
import operator
import stat
from collections.abc import Generator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

from flext_core import r

import flext_cli
from flext_cli import _utilities, p
from flext_cli._utilities import FlextCliUtilitiesAtomicFileRead, _files

if TYPE_CHECKING:
    from collections.abc import Mapping

    from flext_cli import t


class FlextCliUtilitiesFilesPart03:
    """Implementation part for FlextCliUtilitiesFilesPart03."""

    @staticmethod
    def atomic_read_binary_file_receipt(
        file_path: t.Cli.TextPath,
        *,
        required: bool = False,
        owner_uid: int | None = None,
        max_bytes: int | None = None,
    ) -> p.Result[p.Cli.AtomicFileReceipt]:
        """Return the authenticated identity and digest without buffering payload."""
        try:
            receipt = _utilities.FlextCliUtilitiesAtomicFileSnapshot.read_receipt(
                Path(file_path),
                required=required,
                owner_uid=owner_uid,
                max_bytes=max_bytes,
            )
        except OSError as exc:
            return r[p.Cli.AtomicFileReceipt].fail(
                flext_cli.c.Cli.ERR_BINARY_READ_FAILED.format(error=exc), exception=exc
            )
        return r[p.Cli.AtomicFileReceipt].ok(receipt)

    @staticmethod
    @contextmanager
    def atomic_binary_file_reader(
        receipt: p.Cli.AtomicFileReceipt,
    ) -> Generator[p.Cli.AtomicFileReader]:
        """Retain one authenticated descriptor for repeated exact range reads.

        Yields:
            The authenticated scoped reader for the receipt.

        """
        with (_utilities.FlextCliUtilitiesAtomicFileSnapshot).receipt_reader(
            receipt
        ) as reader:
            yield reader

    @staticmethod
    def atomic_read_binary_file_range(
        receipt: p.Cli.AtomicFileReceipt, offset: int, length: int
    ) -> p.Result[bytes]:
        """Read an exact range through the canonical scoped descriptor owner.

        Returns:
            The resulting ``p.Result[bytes]``.

        """
        try:
            with (_utilities.FlextCliUtilitiesAtomicFileSnapshot).receipt_reader(
                receipt
            ) as reader:
                content = reader.read_range(offset, length)
        except OSError as exc:
            return r[bytes].fail(
                flext_cli.c.Cli.ERR_BINARY_READ_FAILED.format(error=exc), exception=exc
            )
        return r[bytes].ok(content)

    @staticmethod
    def atomic_publish_staged_binary_file_receipt_guarded(
        destination_before: p.Cli.AtomicFileReceipt,
        staged: p.Cli.AtomicFileReceipt,
    ) -> p.Result[p.Cli.AtomicFileReceipt]:
        """Consume a streamed staged artifact under exact destination ownership.

        Returns:
            The resulting ``p.Result[p.Cli.AtomicFileReceipt]``.

        """
        concrete_staged = flext_cli.m.Cli.AtomicFileReceipt.model_validate(
            staged.model_dump()
        )
        try:
            published = (
                _utilities.FlextCliUtilitiesAtomicFilePublish
            ).publish_guarded_staged_file(
                flext_cli.m.Cli.AtomicFileReceipt.model_validate(
                    destination_before, from_attributes=True
                ),
                concrete_staged,
            )
        except OSError as exc:
            return r[p.Cli.AtomicFileReceipt].fail(
                flext_cli.c.Cli.ERR_BINARY_WRITE_FAILED.format(error=exc), exception=exc
            )
        concrete = concrete_staged
        return r[p.Cli.AtomicFileReceipt].ok(
            flext_cli.m.Cli.AtomicFileReceipt(
                **concrete.model_dump(
                    exclude={"path", "parent_device", "parent_inode", "version_key"}
                ),
                path=destination_before.path,
                parent_device=destination_before.parent_device,
                parent_inode=destination_before.parent_inode,
                version_key=(_utilities.FlextCliUtilitiesAtomicFileRead).state_key(
                    published
                ),
            )
        )

    @staticmethod
    def files_read_csv_with_headers(
        file_path: t.Cli.TextPath,
    ) -> p.Result[Sequence[Mapping[str, str]]]:
        """Read one CSV file into mapping rows using header row.

        Returns:
            The resulting ``p.Result[Sequence[Mapping[str, str]]]``.

        """

        def _load() -> Sequence[Mapping[str, str]]:
            with Path(file_path).open(
                encoding=flext_cli.c.DEFAULT_ENCODING,
                newline="",
            ) as handle:
                return [dict(row) for row in csv.DictReader(handle)]

        return _files.FlextCliUtilitiesFilesPart02.files_execute(
            _load,
            flext_cli.c.Cli.ERR_CSV_READ_FAILED,
        )

    @staticmethod
    def files_read_binary(file_path: t.Cli.TextPath) -> p.Result[bytes]:
        """Read one binary file.

        Returns:
            The resulting ``p.Result[bytes]``.

        """
        return _files.FlextCliUtilitiesFilesPart02.files_execute(
            lambda: Path(file_path).read_bytes(),
            flext_cli.c.Cli.ERR_BINARY_READ_FAILED,
        )

    @staticmethod
    def atomic_read_binary_file_state(
        file_path: t.Cli.TextPath,
        *,
        required: bool = False,
        owner_uid: int | None = None,
        max_bytes: int | None = None,
    ) -> p.Result[p.Cli.AtomicFileState]:
        """Read exact bytes plus leaf and immediate-parent physical identities.

        ``owner_uid`` fails the read when the authenticated parent or the leaf
        belongs to another uid; ``max_bytes`` fails it when the leaf is larger.

        A required read demands one physical, non-aliased parent directory. An
        optional read of a path whose directory chain is not materialized is
        absence: the returned state carries no leaf and no parent identity.
        Publication still requires an authenticated parent, so materialize the
        planned directory chain and read again before publishing into it.

        Returns:
            The resulting ``p.Result[p.Cli.AtomicFileState]``.

        """
        return FlextCliUtilitiesFilesPart03.atomic_read_binary_file_capture(
            file_path,
            required=required,
            owner_uid=owner_uid,
            max_bytes=max_bytes,
        ).map(operator.itemgetter(0))

    @staticmethod
    def atomic_read_binary_file_capture(
        file_path: t.Cli.TextPath,
        *,
        required: bool = False,
        owner_uid: int | None = None,
        max_bytes: int | None = None,
    ) -> p.Result[tuple[p.Cli.AtomicFileState, p.Cli.AtomicFileReceipt]]:
        """Capture buffered bytes and their receipt from one authenticated read.

        The receipt carries the same leaf and parent observation without copying
        the payload. Absence, owner, size and descriptor guards stay with the
        native reader; no second read can authorize a changed preimage.
        The generic result factory preserves the typed payload without creating
        a specialized Pydantic result class for each capture.

        Returns:
            The original state and payload-free receipt for the same version.

        """
        path = Path(file_path)
        try:
            parent, state, content = (
                _utilities.FlextCliUtilitiesAtomicFileState.read_authenticated_state(
                    path,
                    required=required,
                    owner_uid=owner_uid,
                    max_bytes=max_bytes,
                )
            )
        except OSError as exc:
            return r.fail(
                flext_cli.c.Cli.ERR_BINARY_READ_FAILED.format(error=exc),
                exception=exc,
            )
        snapshot = flext_cli.m.Cli.AtomicFileState(
            path=path,
            parent_device=None if parent is None else parent.st_dev,
            parent_inode=None if parent is None else parent.st_ino,
            content=content,
            mode=None if state is None else stat.S_IMODE(state.st_mode),
            device=None if state is None else state.st_dev,
            inode=None if state is None else state.st_ino,
            link_count=None if state is None else state.st_nlink,
            file_attributes=(
                None if state is None else getattr(state, "st_file_attributes", None)
            ),
            reparse_tag=(
                None if state is None else getattr(state, "st_reparse_tag", None)
            ),
        )
        receipt = flext_cli.m.Cli.AtomicFileReceipt(
            path=snapshot.path,
            parent_device=snapshot.parent_device,
            parent_inode=snapshot.parent_inode,
            mode=snapshot.mode,
            device=snapshot.device,
            inode=snapshot.inode,
            link_count=snapshot.link_count,
            file_attributes=snapshot.file_attributes,
            reparse_tag=snapshot.reparse_tag,
            size=None if content is None else len(content),
            sha256=(
                None
                if content is None
                else FlextCliUtilitiesFilesPart03.sha256_bytes(content)
            ),
            version_key=(
                None
                if state is None
                else _utilities.FlextCliUtilitiesAtomicFileRead.state_key(state)
            ),
        )
        return r.ok((
            snapshot,
            receipt,
        ))

    @staticmethod
    def atomic_iter_binary_file(
        file_path: t.Cli.TextPath,
    ) -> Generator[bytes]:
        """Yield bytes from one authenticated descriptor without buffering the file.

        Physical path and version failures propagate from the descriptor owners.

        Yields:
            Complete byte blocks from the required physical file.

        Raises:
            FileNotFoundError: If the required file is missing.

        """
        path = (_utilities.FlextCliUtilitiesAtomicFilePath).validate_atomic_path(
            Path(file_path)
        )
        with (_utilities.FlextCliUtilitiesAtomicFileDescriptor).parent_descriptor(
            path
        ) as parent:
            state = _utilities.FlextCliUtilitiesAtomicFileState.file_destination_state(
                path, parent=parent
            )
            if state is None:
                message = f"required atomic file is missing: {path}"
                raise FileNotFoundError(errno.ENOENT, message, path)
            with _utilities.FlextCliUtilitiesAtomicFileDescriptor.entry_descriptor(
                parent, path, FlextCliUtilitiesAtomicFileRead.READ_FLAGS
            ) as descriptor:
                yield from _utilities.FlextCliUtilitiesAtomicFileRead.descriptor_chunks(
                    descriptor, path, state
                )
                (
                    _utilities.FlextCliUtilitiesAtomicFileState
                ).assert_destination_unchanged(path, state, parent=parent)
            (_utilities.FlextCliUtilitiesAtomicFileDescriptor).assert_parent_unchanged(
                parent
            )

    @staticmethod
    def atomic_publish_staged_binary_file_guarded(
        destination_before: p.Cli.AtomicFileState,
        staged: p.Cli.AtomicFileState,
    ) -> p.Result[p.Cli.AtomicFileState]:
        """Consume one authenticated staged file under the caller's lock.

        Returns:
            The resulting ``p.Result[p.Cli.AtomicFileState]``.

        """
        try:
            published = (
                _utilities.FlextCliUtilitiesAtomicFilePublish
            ).publish_guarded_staged_file(
                destination_before,
                staged,
            )
        except OSError as exc:
            return r[p.Cli.AtomicFileState].fail(
                flext_cli.c.Cli.ERR_BINARY_WRITE_FAILED.format(error=exc),
            )
        return r[p.Cli.AtomicFileState].ok(
            flext_cli.m.Cli.AtomicFileState(
                path=destination_before.path,
                parent_device=destination_before.parent_device,
                parent_inode=destination_before.parent_inode,
                content=staged.content,
                mode=stat.S_IMODE(published.st_mode),
                device=published.st_dev,
                inode=published.st_ino,
                link_count=published.st_nlink,
                file_attributes=getattr(published, "st_file_attributes", None),
                reparse_tag=getattr(published, "st_reparse_tag", None),
            ),
        )

    @staticmethod
    def files_list_directory_names(
        file_path: t.Cli.TextPath,
    ) -> p.Result[Sequence[str]]:
        """Return sorted child directory names for one path.

        Returns:
            Sorted child directory names for one path.

        """
        path = Path(file_path)
        if not path.exists():
            return r[Sequence[str]].ok(())

        def _list() -> Sequence[str]:
            names = sorted(entry.name for entry in path.iterdir() if entry.is_dir())
            return tuple(names)

        return _files.FlextCliUtilitiesFilesPart02.files_execute(
            _list,
            flext_cli.c.Cli.ERR_TEXT_READ_FAILED,
        )

    @staticmethod
    def sha256_content(content: str) -> str:
        """Return the SHA-256 hex digest for text content.

        Returns:
            The SHA-256 hex digest for text content.

        """
        return hashlib.sha256(content.encode(flext_cli.c.DEFAULT_ENCODING)).hexdigest()

    @staticmethod
    def sha256_bytes(content: bytes) -> str:
        """Return the SHA-256 hex digest for exact binary content.

        Returns:
            The SHA-256 hex digest for exact binary content.

        """
        return hashlib.sha256(content).hexdigest()

    @staticmethod
    def sha256_file(file_path: t.Cli.TextPath) -> str:
        """Return the SHA-256 hex digest for a file on disk.

        Returns:
            The SHA-256 hex digest for a file on disk.

        """
        path = Path(file_path)
        hasher = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                hasher.update(chunk)
        return hasher.hexdigest()


__all__: list[str] = ["FlextCliUtilitiesFilesPart03"]
