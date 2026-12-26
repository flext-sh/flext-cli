# AUTO-GENERATED FILE — Regenerate with: make check
"""Generic filesystem helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING

from flext_cli import c

if TYPE_CHECKING:
    from collections.abc import Callable, Generator, Mapping, MutableSequence, Sequence
    from contextlib import AbstractContextManager
    from io import BytesIO
    from pathlib import Path
    from typing import Literal

    from flext_cli import m, p, t


class _FlextCliUtilitiesFilesBinaryReads:
    """Calls to ``FlextCliUtilitiesFilesBinaryReads``."""

    @staticmethod
    def atomic_binary_file_reader(
        receipt: p.Cli.AtomicFileReceipt,
    ) -> AbstractContextManager[p.Cli.AtomicFileReader]:
        """Retain one authenticated descriptor for repeated exact range reads.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.atomic_binary_file_reader(receipt)

    @staticmethod
    def atomic_iter_binary_file(
        file_path: t.Cli.TextPath,
    ) -> Generator[bytes]:
        """Yield bytes from one authenticated descriptor without buffering the file.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.atomic_iter_binary_file(file_path)

    @staticmethod
    def atomic_publish_staged_binary_file_guarded(
        destination_before: p.Cli.AtomicFileState,
        staged: p.Cli.AtomicFileState,
    ) -> p.Result[p.Cli.AtomicFileState]:
        """Consume one authenticated staged file under the caller's lock.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.atomic_publish_staged_binary_file_guarded(
            destination_before, staged
        )

    @staticmethod
    def atomic_publish_staged_binary_file_receipt_guarded(
        destination_before: p.Cli.AtomicFileReceipt,
        staged: p.Cli.AtomicFileReceipt,
    ) -> p.Result[p.Cli.AtomicFileReceipt]:
        """Consume a streamed staged artifact under exact destination ownership.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.atomic_publish_staged_binary_file_receipt_guarded(
            destination_before, staged
        )

    @staticmethod
    def atomic_read_binary_file_capture(
        file_path: t.Cli.TextPath,
        *,
        required: bool = False,
        owner_uid: int | None = None,
        max_bytes: int | None = None,
    ) -> p.Result[tuple[p.Cli.AtomicFileState, p.Cli.AtomicFileReceipt]]:
        """Capture buffered bytes and their receipt from one authenticated read.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.atomic_read_binary_file_capture(
            file_path, required=required, owner_uid=owner_uid, max_bytes=max_bytes
        )

    @staticmethod
    def atomic_read_binary_file_range(
        receipt: p.Cli.AtomicFileReceipt, offset: int, length: int
    ) -> p.Result[bytes]:
        """Read an exact range through the canonical scoped descriptor owner.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.atomic_read_binary_file_range(receipt, offset, length)

    @staticmethod
    def atomic_read_binary_file_receipt(
        file_path: t.Cli.TextPath,
        *,
        required: bool = False,
        owner_uid: int | None = None,
        max_bytes: int | None = None,
    ) -> p.Result[p.Cli.AtomicFileReceipt]:
        """Return the authenticated identity and digest without buffering payload."""
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.atomic_read_binary_file_receipt(
            file_path, required=required, owner_uid=owner_uid, max_bytes=max_bytes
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

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.atomic_read_binary_file_state(
            file_path, required=required, owner_uid=owner_uid, max_bytes=max_bytes
        )

    @staticmethod
    def files_list_directory_names(
        file_path: t.Cli.TextPath,
    ) -> p.Result[Sequence[str]]:
        """Return sorted child directory names for one path.

        The part documents the rest.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.files_list_directory_names(file_path)

    @staticmethod
    def files_read_binary(file_path: t.Cli.TextPath) -> p.Result[bytes]:
        """Read one binary file.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.files_read_binary(file_path)

    @staticmethod
    def files_read_csv_with_headers(
        file_path: t.Cli.TextPath,
    ) -> p.Result[Sequence[Mapping[str, str]]]:
        """Read one CSV file into mapping rows using header row.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.files_read_csv_with_headers(file_path)

    @staticmethod
    def sha256_bytes(content: bytes) -> str:
        """Return the SHA-256 hex digest for exact binary content.

        The part documents the rest.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.sha256_bytes(content)

    @staticmethod
    def sha256_content(content: str) -> str:
        """Return the SHA-256 hex digest for text content.

        The part documents the rest.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.sha256_content(content)

    @staticmethod
    def sha256_file(file_path: t.Cli.TextPath) -> str:
        """Return the SHA-256 hex digest for a file on disk.

        The part documents the rest.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesBinaryReads

        part = FlextCliUtilitiesFilesBinaryReads
        return part.sha256_file(file_path)


class _FlextCliUtilitiesFilesFormats:
    """Calls to ``FlextCliUtilitiesFilesFormats``."""

    @staticmethod
    def csv_dumps(rows: list[list[str]], *, delimiter: str = ",") -> str:
        """Serialize rows into a CSV-encoded string with LF terminators.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesFormats

        part = FlextCliUtilitiesFilesFormats
        return part.csv_dumps(rows, delimiter=delimiter)

    @staticmethod
    def csv_loads(text: str, *, delimiter: str = ",") -> p.Result[list[list[str]]]:
        """Parse a CSV-encoded string into a list of rows.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesFormats

        part = FlextCliUtilitiesFilesFormats
        return part.csv_loads(text, delimiter=delimiter)

    @staticmethod
    def files_copy_directory(
        source_path: t.Cli.TextPath,
        dest_path: t.Cli.TextPath,
        *,
        dirs_exist_ok: bool = False,
    ) -> p.Result[Path]:
        """Recursively copy *source_path* to *dest_path*, returning the destination.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesFormats

        part = FlextCliUtilitiesFilesFormats
        return part.files_copy_directory(
            source_path, dest_path, dirs_exist_ok=dirs_exist_ok
        )

    @staticmethod
    def files_create_temporary_directory(
        *,
        prefix: str = "flext-cli-",
        suffix: str = "",
        parent_path: t.Cli.TextPath | None = None,
    ) -> p.Result[Path]:
        """Create one temporary directory and return its path for caller cleanup.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesFormats

        part = FlextCliUtilitiesFilesFormats
        return part.files_create_temporary_directory(
            prefix=prefix, suffix=suffix, parent_path=parent_path
        )

    @staticmethod
    def files_detect_format_from_content(
        content: str
        | bytes
        | m.ConfigMap
        | m.Dict
        | p.BaseModel
        | t.JsonMapping
        | Sequence[Sequence[str]],
        name: str,
        fmt: str = c.Cli.FILE_FORMAT_AUTO,
    ) -> str:
        """Detect file format from explicit hint, content shape, or extension.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesFormats

        part = FlextCliUtilitiesFilesFormats
        return part.files_detect_format_from_content(content, name, fmt)

    @staticmethod
    def files_detect_format_from_path(
        path: t.Cli.TextPath,
        fmt: str = c.Cli.FILE_FORMAT_AUTO,
    ) -> str:
        """Detect file format from a path extension.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesFormats

        part = FlextCliUtilitiesFilesFormats
        return part.files_detect_format_from_path(path, fmt)

    @staticmethod
    def files_load_auto_mapping(file_path: t.Cli.TextPath) -> p.Result[t.JsonMapping]:
        """Load JSON/YAML file and normalize to one mapping payload.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesFormats

        part = FlextCliUtilitiesFilesFormats
        return part.files_load_auto_mapping(file_path)

    @staticmethod
    def files_remove_directory(directory_path: t.Cli.TextPath) -> p.Result[bool]:
        """Remove one directory tree while rejecting non-directory paths.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesFormats

        part = FlextCliUtilitiesFilesFormats
        return part.files_remove_directory(directory_path)


class _FlextCliUtilitiesFilesGuardedPublication:
    """Calls to ``FlextCliUtilitiesFilesGuardedPublication``."""

    @staticmethod
    def atomic_create_binary_file_guarded(
        file_path: t.Cli.TextPath,
        data: bytes,
        *,
        options: m.Cli.AtomicWriteOptions,
        max_bytes: int | None = None,
    ) -> p.Result[p.Cli.AtomicFileState]:
        """Create one absent file and return its authenticated published state.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesGuardedPublication

        part = FlextCliUtilitiesFilesGuardedPublication
        return part.atomic_create_binary_file_guarded(
            file_path, data, options=options, max_bytes=max_bytes
        )

    @staticmethod
    def atomic_verify_binary_file_states(
        expected_states: Sequence[p.Cli.AtomicFileState],
        *,
        read_only_states: Sequence[p.Cli.AtomicFileState] = (),
        nonsecret_source_paths: Sequence[Path] = (),
    ) -> p.Result[Literal[True]]:
        """Verify one coherent set of physical file states without reread fallback.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesGuardedPublication

        part = FlextCliUtilitiesFilesGuardedPublication
        return part.atomic_verify_binary_file_states(
            expected_states,
            read_only_states=read_only_states,
            nonsecret_source_paths=nonsecret_source_paths,
        )


class _FlextCliUtilitiesFilesPhysicalDirectories:
    """Calls to ``FlextCliUtilitiesFilesPhysicalDirectories``."""

    @staticmethod
    def atomic_cleanup_physical_tree_guarded(
        manifest: p.Cli.AtomicPhysicalTreeManifest,
    ) -> p.Result[bool]:
        """Delete only an unchanged manifested tree under one exclusive lock.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import (
            FlextCliUtilitiesFilesPhysicalDirectories,
        )

        part = FlextCliUtilitiesFilesPhysicalDirectories
        return part.atomic_cleanup_physical_tree_guarded(manifest)

    @staticmethod
    def atomic_create_directory_chain_guarded(
        plan: p.Cli.AtomicDirectoryChainPlan,
        *,
        permission_mode: int,
        created: MutableSequence[p.Cli.AtomicDirectoryState] | None = None,
        durability: c.Cli.WriteDurability = c.Cli.WriteDurability.DURABLE,
    ) -> p.Result[Sequence[p.Cli.AtomicDirectoryState]]:
        """Materialize a planned chain under the caller's exclusive lock.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import (
            FlextCliUtilitiesFilesPhysicalDirectories,
        )

        part = FlextCliUtilitiesFilesPhysicalDirectories
        return part.atomic_create_directory_chain_guarded(
            plan,
            permission_mode=permission_mode,
            created=created,
            durability=durability,
        )

    @staticmethod
    def atomic_create_empty_directory_guarded(
        before: p.Cli.AtomicDirectoryState,
        *,
        permission_mode: int,
    ) -> p.Result[p.Cli.AtomicDirectoryState]:
        """Create one exact empty directory under the caller's exclusive lock.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import (
            FlextCliUtilitiesFilesPhysicalDirectories,
        )

        part = FlextCliUtilitiesFilesPhysicalDirectories
        return part.atomic_create_empty_directory_guarded(
            before, permission_mode=permission_mode
        )

    @staticmethod
    def atomic_delete_empty_directory_guarded(
        state: p.Cli.AtomicDirectoryState,
        *,
        durable: bool = True,
    ) -> p.Result[bool]:
        """Delete one exact empty directory under the caller's exclusive lock.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import (
            FlextCliUtilitiesFilesPhysicalDirectories,
        )

        part = FlextCliUtilitiesFilesPhysicalDirectories
        return part.atomic_delete_empty_directory_guarded(state, durable=durable)

    @staticmethod
    def atomic_directory_query_value(
        inventory: p.Cli.AtomicDirectoryInventory,
        name: str,
        predicate: Literal["exists", "isfile", "isdir"],
    ) -> bool:
        """Read one native filesystem predicate from its captured receipt.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import (
            FlextCliUtilitiesFilesPhysicalDirectories,
        )

        part = FlextCliUtilitiesFilesPhysicalDirectories
        return part.atomic_directory_query_value(inventory, name, predicate)

    @staticmethod
    def atomic_inventory_physical_directory(
        root_path: t.Cli.TextPath,
    ) -> p.Result[p.Cli.AtomicDirectoryInventory]:
        """Capture immediate namespace elections without reading descendant bytes.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import (
            FlextCliUtilitiesFilesPhysicalDirectories,
        )

        part = FlextCliUtilitiesFilesPhysicalDirectories
        return part.atomic_inventory_physical_directory(root_path)

    @staticmethod
    def atomic_inventory_physical_tree(
        root_path: t.Cli.TextPath,
        reference: p.Cli.AtomicPhysicalTreeManifest | None = None,
    ) -> p.Result[p.Cli.AtomicPhysicalTreeManifest]:
        """Return an exact descriptor-authenticated tree manifest.

        The part documents the rest.

        """
        from flext_cli._utilities._files import (
            FlextCliUtilitiesFilesPhysicalDirectories,
        )

        part = FlextCliUtilitiesFilesPhysicalDirectories
        return part.atomic_inventory_physical_tree(root_path, reference)

    @staticmethod
    def atomic_merge_directory_query_receipts(
        inventories: tuple[p.Cli.AtomicDirectoryInventory, ...],
        topology: tuple[p.Cli.AtomicDirectoryChainPlan, ...],
        *,
        queries: Mapping[
            int, set[tuple[str, Literal["exists", "isfile", "isdir"]]]
        ] = MappingProxyType({}),
        membership_queries: Mapping[int, set[t.StrTuple]] = MappingProxyType({}),
    ) -> tuple[
        tuple[p.Cli.AtomicDirectoryInventory, ...],
        tuple[p.Cli.AtomicDirectoryChainPlan, ...],
    ]:
        """Forward original epochs and working selectors to their sole merge owner.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import (
            FlextCliUtilitiesFilesPhysicalDirectories,
        )

        part = FlextCliUtilitiesFilesPhysicalDirectories
        return part.atomic_merge_directory_query_receipts(
            inventories,
            topology,
            queries=queries,
            membership_queries=membership_queries,
        )

    @staticmethod
    def atomic_plan_directory_chain(
        directory_path: t.Cli.TextPath,
    ) -> p.Result[p.Cli.AtomicDirectoryChainPlan]:
        """Plan missing ancestors from one exact existing physical anchor.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import (
            FlextCliUtilitiesFilesPhysicalDirectories,
        )

        part = FlextCliUtilitiesFilesPhysicalDirectories
        return part.atomic_plan_directory_chain(directory_path)

    @staticmethod
    def atomic_read_empty_directory_state(
        directory_path: t.Cli.TextPath,
        *,
        required: bool = False,
    ) -> p.Result[p.Cli.AtomicDirectoryState]:
        """Read exact absence or one stable physical empty-directory identity.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import (
            FlextCliUtilitiesFilesPhysicalDirectories,
        )

        part = FlextCliUtilitiesFilesPhysicalDirectories
        return part.atomic_read_empty_directory_state(directory_path, required=required)

    @staticmethod
    def atomic_verify_directory_queries(
        inventories: tuple[p.Cli.AtomicDirectoryInventory, ...],
        topology: tuple[p.Cli.AtomicDirectoryChainPlan, ...],
        *,
        publications: tuple[tuple[p.Cli.AtomicFileState, p.Cli.AtomicFileState], ...]
        | m.Cli.AtomicDirectoryQueryEffects = (),
        directory_publications: tuple[p.Cli.AtomicDirectoryState, ...] = (),
        observations: p.Cli.AtomicDirectoryObservations | None = None,
    ) -> p.Result[bool]:
        """Verify native source queries without authorizing publication effects.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import (
            FlextCliUtilitiesFilesPhysicalDirectories,
        )

        part = FlextCliUtilitiesFilesPhysicalDirectories
        return part.atomic_verify_directory_queries(
            inventories,
            topology,
            publications=publications,
            directory_publications=directory_publications,
            observations=observations,
        )


class _FlextCliUtilitiesFilesTextFormats:
    """Calls to ``FlextCliUtilitiesFilesTextFormats``."""

    @staticmethod
    def files_delete(file_path: t.Cli.TextPath) -> p.Result[bool]:
        """Delete one file-system path using canonical error handling.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesTextFormats

        part = FlextCliUtilitiesFilesTextFormats
        return part.files_delete(file_path)

    @staticmethod
    def files_read_json(file_path: t.Cli.TextPath) -> p.Result[t.JsonValue]:
        """Read one JSON file and validate to canonical JSON value.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesTextFormats

        part = FlextCliUtilitiesFilesTextFormats
        return part.files_read_json(file_path)

    @staticmethod
    def files_read_json_model[M: t.Cli.ModelLike](
        file_path: t.Cli.TextPath,
        model_type: t.ModelClass[M],
    ) -> p.Result[M]:
        """Read one JSON file directly into one Pydantic model.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesTextFormats

        part = FlextCliUtilitiesFilesTextFormats
        return part.files_read_json_model(file_path, model_type)

    @staticmethod
    def files_read_text(file_path: t.Cli.TextPath) -> p.Result[str]:
        """Read one UTF-8 text file.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesTextFormats

        part = FlextCliUtilitiesFilesTextFormats
        return part.files_read_text(file_path)

    @staticmethod
    def files_read_yaml(file_path: t.Cli.TextPath) -> p.Result[t.JsonValue]:
        """Read one YAML file and validate to canonical JSON value.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesTextFormats

        part = FlextCliUtilitiesFilesTextFormats
        return part.files_read_yaml(file_path)

    @staticmethod
    def files_write_csv(
        file_path: t.Cli.TextPath,
        rows: Sequence[Sequence[str]],
    ) -> p.Result[bool]:
        """Write one CSV file from row sequence.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesTextFormats

        part = FlextCliUtilitiesFilesTextFormats
        return part.files_write_csv(file_path, rows)

    @staticmethod
    def files_write_text(file_path: t.Cli.TextPath, content: str) -> p.Result[bool]:
        """Write one UTF-8 text file.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesTextFormats

        part = FlextCliUtilitiesFilesTextFormats
        return part.files_write_text(file_path, content)


class _FlextCliUtilitiesFilesWrites:
    """Calls to ``FlextCliUtilitiesFilesWrites``."""

    @staticmethod
    def atomic_delete_binary_file_guarded(
        state: p.Cli.AtomicFileState,
        *,
        published_paths: MutableSequence[Path] | None = None,
        durable: bool = True,
    ) -> p.Result[bool]:
        """Delete one complete physical file version under the caller's lock.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesWrites

        part = FlextCliUtilitiesFilesWrites
        return part.atomic_delete_binary_file_guarded(
            state, published_paths=published_paths, durable=durable
        )

    @staticmethod
    def atomic_write_binary_file_guarded(
        before: p.Cli.AtomicFileState,
        data: bytes,
        *,
        permission_mode: int | None,
        published_paths: MutableSequence[Path] | None = None,
        durability: c.Cli.WriteDurability = c.Cli.WriteDurability.DURABLE,
    ) -> p.Result[bool]:
        """Publish bytes and mode from one complete physical-state precondition.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesWrites

        part = FlextCliUtilitiesFilesWrites
        return part.atomic_write_binary_file_guarded(
            before,
            data,
            permission_mode=permission_mode,
            published_paths=published_paths,
            durability=durability,
        )

    @staticmethod
    def atomic_write_text_file(
        file_path: t.Cli.TextPath,
        content: str,
        *,
        durability: c.Cli.WriteDurability = c.Cli.WriteDurability.DURABLE,
    ) -> p.Result[bool]:
        """Write a text file atomically via the shared byte primitive.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesWrites

        part = FlextCliUtilitiesFilesWrites
        return part.atomic_write_text_file(file_path, content, durability=durability)

    @staticmethod
    def atomic_write_text_file_guarded(
        before: p.Cli.AtomicFileState,
        content: str,
    ) -> p.Result[bool]:
        """Publish under a lock after one complete physical-state precondition.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesWrites

        part = FlextCliUtilitiesFilesWrites
        return part.atomic_write_text_file_guarded(before, content)

    @staticmethod
    def ensure_dir(path: t.Cli.TextPath) -> p.Result[Path]:
        """Create a directory tree when missing and return the resolved path.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesWrites

        part = FlextCliUtilitiesFilesWrites
        return part.ensure_dir(path)

    @staticmethod
    def files_copy(
        source_path: t.Cli.TextPath,
        destination_path: t.Cli.TextPath,
    ) -> p.Result[bool]:
        """Copy one file preserving metadata.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesWrites

        part = FlextCliUtilitiesFilesWrites
        return part.files_copy(source_path, destination_path)

    @staticmethod
    def files_execute[T](
        operation_func: t.Cli.NullaryOperation[T],
        error_template: str,
        **format_kwargs: t.Scalar,
    ) -> p.Result[T]:
        """Execute one operation and map common runtime errors to ``r``.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesWrites

        part = FlextCliUtilitiesFilesWrites
        return part.files_execute(operation_func, error_template, **format_kwargs)

    @staticmethod
    def files_execute_bool[T](
        operation_func: t.Cli.NullaryOperation[T],
        error_template: str,
        **format_kwargs: t.Scalar,
    ) -> p.Result[bool]:
        """Execute one operation that should return a success boolean.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesWrites

        part = FlextCliUtilitiesFilesWrites
        return part.files_execute_bool(operation_func, error_template, **format_kwargs)

    @staticmethod
    def files_save_bytes(
        save: Callable[[BytesIO], None],
        error: str,
        *,
        catch: tuple[type[Exception], ...] = (OSError, TypeError, ValueError),
    ) -> p.Result[bytes]:
        """Serialize a native document into nonempty bytes without copying it.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesWrites

        part = FlextCliUtilitiesFilesWrites
        return part.files_save_bytes(save, error, catch=catch)

    @staticmethod
    def files_write_binary(
        file_path: t.Cli.TextPath,
        data: bytes,
        *,
        durability: c.Cli.WriteDurability = c.Cli.WriteDurability.DURABLE,
    ) -> p.Result[bool]:
        """Write one binary file atomically in its destination directory.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._files import FlextCliUtilitiesFilesWrites

        part = FlextCliUtilitiesFilesWrites
        return part.files_write_binary(file_path, data, durability=durability)


class FlextCliUtilitiesFiles(
    _FlextCliUtilitiesFilesBinaryReads,
    _FlextCliUtilitiesFilesFormats,
    _FlextCliUtilitiesFilesGuardedPublication,
    _FlextCliUtilitiesFilesPhysicalDirectories,
    _FlextCliUtilitiesFilesTextFormats,
    _FlextCliUtilitiesFilesWrites,
):
    """Public facade for FlextCliUtilitiesFiles."""


__all__: list[str] = ["FlextCliUtilitiesFiles"]
