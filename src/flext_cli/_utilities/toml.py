# AUTO-GENERATED FILE — Regenerate with: make check
"""Generic TOML helpers shared through ``u.Cli.toml_*``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path
    from typing import TypeIs

    from tomlkit.items import AoT, Array, InlineTable, Item, Table
    from tomlkit.toml_document import TOMLDocument

    from flext_cli import p, t


class _FlextCliUtilitiesTomlConversion:
    """Calls to ``FlextCliUtilitiesTomlConversion``."""

    @staticmethod
    def toml_aot() -> AoT:
        """Create a new TOML array-of-tables.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_aot()

    @staticmethod
    def toml_array(items: Sequence[str]) -> Array:
        """Create a multiline TOML array.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_array(items)

    @staticmethod
    def toml_as_mapping(value: t.Cli.TomlMappingSource | None) -> t.JsonMapping | None:
        """Validate a TOML mapping once and retain its typed plain dictionary.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_as_mapping(value)

    @staticmethod
    def toml_as_string_list(value: t.Cli.TomlStringListSource | None) -> Sequence[str]:
        """Normalize a TOML array into a string sequence.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_as_string_list(value)

    @staticmethod
    def toml_document() -> TOMLDocument:
        """Create a new TOML document.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_document()

    @staticmethod
    def toml_document_from_mapping(mapping: t.JsonMapping) -> TOMLDocument:
        """Build one TOML document from a validated plain mapping.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_document_from_mapping(mapping)

    @staticmethod
    def toml_dumps(doc: TOMLDocument) -> str:
        """Serialize a TOML document to text (round-trip preserving).

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_dumps(doc)

    @staticmethod
    def toml_mapping_from_text(text: str) -> t.JsonMapping | None:
        """Parse TOML text into one validated plain mapping.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_mapping_from_text(text)

    @staticmethod
    def toml_mapping_from_text_result(text: str) -> p.Result[t.JsonMapping]:
        """Parse TOML text while retaining the native failure and its location.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_mapping_from_text_result(text)

    @staticmethod
    def toml_parse_text(text: str) -> TOMLDocument | None:
        """Parse TOML text, returning ``None`` on invalid input.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_parse_text(text)

    @staticmethod
    def toml_string_list_change(
        current: Sequence[str],
        expected: Sequence[str],
        *,
        sort_values: bool,
    ) -> list[str] | None:
        """Return the normalized expected string list when it differs.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_string_list_change(current, expected, sort_values=sort_values)

    @staticmethod
    def toml_table(*, super_table: bool = False) -> Table:
        """Create a new TOML table (``super_table`` for a dotted parent table).

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_table(super_table=super_table)

    @staticmethod
    def toml_unwrap_item(
        value: t.Cli.TomlMappingSource | t.JsonValue | None,
    ) -> t.JsonValue:
        """Unwrap native TOML and validate its exact JSON-compatible value.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlConversion

        part = FlextCliUtilitiesTomlConversion
        return part.toml_unwrap_item(value)


class _FlextCliUtilitiesTomlDocuments:
    """Calls to ``FlextCliUtilitiesTomlDocuments``."""

    @staticmethod
    def toml_read(path: Path) -> TOMLDocument | None:
        """Read a TOML document, returning ``None`` only when the file is missing.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlDocuments

        part = FlextCliUtilitiesTomlDocuments
        return part.toml_read(path)

    @staticmethod
    def toml_read_document(
        path: Path, *, source: str | None = None
    ) -> p.Result[TOMLDocument]:
        """Read a TOML document at the typed ``r`` boundary.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlDocuments

        part = FlextCliUtilitiesTomlDocuments
        return part.toml_read_document(path, source=source)

    @staticmethod
    def toml_read_json(path: Path) -> p.Result[t.JsonMapping]:
        """Read TOML and return the unwrapped root table as ``JsonMapping``.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlDocuments

        part = FlextCliUtilitiesTomlDocuments
        return part.toml_read_json(path)

    @staticmethod
    def toml_write_document(path: Path, doc: TOMLDocument) -> p.Result[bool]:
        """Write a TOML document and format managed pyproject files.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlDocuments

        part = FlextCliUtilitiesTomlDocuments
        return part.toml_write_document(path, doc)


class _FlextCliUtilitiesTomlMappingWrites:
    """Calls to ``FlextCliUtilitiesTomlMappingWrites``."""

    @staticmethod
    def toml_write_mapping(path: Path, mapping: t.JsonMapping) -> p.Result[bool]:
        """Write one validated plain mapping as TOML through the canonical writer.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlMappingWrites

        part = FlextCliUtilitiesTomlMappingWrites
        return part.toml_write_mapping(path, mapping)


class _FlextCliUtilitiesTomlPaths:
    """Calls to ``FlextCliUtilitiesTomlPaths``."""

    @staticmethod
    def toml_ensure_tool_table(doc: TOMLDocument) -> Table:
        """Return the top-level ``[tool]`` table.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlPaths

        part = FlextCliUtilitiesTomlPaths
        return part.toml_ensure_tool_table(doc)

    @staticmethod
    def toml_mapping_child(container: t.JsonMapping, key: str) -> t.JsonMapping | None:
        """Return a plain mapping child from one normalized TOML mapping.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlPaths

        part = FlextCliUtilitiesTomlPaths
        return part.toml_mapping_child(container, key)

    @staticmethod
    def toml_mapping_ensure_path(
        parent: t.MutableJsonMapping,
        path: Sequence[str],
    ) -> t.MutableJsonMapping:
        """Return one nested mutable mapping path, creating tables as needed.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlPaths

        part = FlextCliUtilitiesTomlPaths
        return part.toml_mapping_ensure_path(parent, path)

    @staticmethod
    def toml_mapping_ensure_table(parent: t.MutableJsonMapping, key: str) -> t.JsonDict:
        """Return one mutable plain mapping child, creating it when missing.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlPaths

        part = FlextCliUtilitiesTomlPaths
        return part.toml_mapping_ensure_table(parent, key)

    @staticmethod
    def toml_mapping_path(
        parent: t.JsonMapping,
        path: Sequence[str],
    ) -> t.MutableJsonMapping | None:
        """Return one nested mutable mapping path without creating missing tables.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlPaths

        part = FlextCliUtilitiesTomlPaths
        return part.toml_mapping_path(parent, path)

    @staticmethod
    def toml_remove_key_if_present(container: TOMLDocument | Table, key: str) -> bool:
        """Remove a TOML key when it exists; return True if removed.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlPaths

        part = FlextCliUtilitiesTomlPaths
        return part.toml_remove_key_if_present(container, key)

    @staticmethod
    def toml_table_path(
        parent: TOMLDocument | Table,
        path: Sequence[str],
    ) -> Table | None:
        """Return a nested table path without creating missing tables.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlPaths

        part = FlextCliUtilitiesTomlPaths
        return part.toml_table_path(parent, path)

    @staticmethod
    def toml_value(container: t.Cli.TomlParent, key: str) -> t.JsonValue | None:
        """Return a normalized TOML value from a container.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlPaths

        part = FlextCliUtilitiesTomlPaths
        return part.toml_value(container, key)


class _FlextCliUtilitiesTomlStringLists:
    """Calls to ``FlextCliUtilitiesTomlStringLists``."""

    @staticmethod
    def toml_dot_path(*parts: str) -> str:
        """Build one dotted TOML path from non-empty segments.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlStringLists

        part = FlextCliUtilitiesTomlStringLists
        return part.toml_dot_path(*parts)

    @staticmethod
    def toml_mapping_sync_string_list(
        container: t.MutableJsonMapping,
        key: str,
        expected: Sequence[str],
        *,
        sort_values: bool = False,
    ) -> bool:
        """Synchronize a plain string-list field; return True if mutated.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlStringLists

        part = FlextCliUtilitiesTomlStringLists
        return part.toml_mapping_sync_string_list(
            container, key, expected, sort_values=sort_values
        )


class _FlextCliUtilitiesTomlSync:
    """Calls to ``FlextCliUtilitiesTomlSync``."""

    @staticmethod
    def toml_mapping_merge_string_list(
        container: t.MutableJsonMapping,
        key: str,
        required: Sequence[str],
    ) -> bool:
        """Merge required values into a plain string-list; return True if mutated.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlSync

        part = FlextCliUtilitiesTomlSync
        return part.toml_mapping_merge_string_list(container, key, required)

    @staticmethod
    def toml_mapping_remove_key_if_present(
        container: t.MutableJsonMapping,
        key: str,
    ) -> bool:
        """Remove one plain mapping key when it exists; return True if removed.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlSync

        part = FlextCliUtilitiesTomlSync
        return part.toml_mapping_remove_key_if_present(container, key)

    @staticmethod
    def toml_mapping_sync_value(
        container: t.MutableJsonMapping,
        key: str,
        expected: t.JsonValue,
    ) -> bool:
        """Synchronize a scalar/structured plain TOML value; return True if mutated.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlSync

        part = FlextCliUtilitiesTomlSync
        return part.toml_mapping_sync_value(container, key, expected)

    @staticmethod
    def toml_sync_document_values(
        document: TOMLDocument | Table | InlineTable,
        payload: t.JsonMapping,
        *,
        prune: bool = False,
    ) -> None:
        """Synchronize native TOML values while preserving unchanged source items.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlSync

        part = FlextCliUtilitiesTomlSync
        part.toml_sync_document_values(document, payload, prune=prune)

    @staticmethod
    def toml_sync_string_list(
        container: t.Cli.TomlParent,
        key: str,
        expected: Sequence[str],
        *,
        sort_values: bool = False,
    ) -> bool:
        """Synchronize a TOML string-array value; return True if mutated.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlSync

        part = FlextCliUtilitiesTomlSync
        return part.toml_sync_string_list(
            container, key, expected, sort_values=sort_values
        )

    @staticmethod
    def toml_sync_value(
        container: t.Cli.TomlParent,
        key: str,
        expected: t.JsonValue,
    ) -> bool:
        """Synchronize a scalar TOML value; return True if mutated.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlSync

        part = FlextCliUtilitiesTomlSync
        return part.toml_sync_value(container, key, expected)


class _FlextCliUtilitiesTomlTables:
    """Calls to ``FlextCliUtilitiesTomlTables``."""

    @staticmethod
    def toml_array_item_comments(
        container: t.Cli.TomlDocument | t.Cli.TomlTable,
        key: str,
    ) -> Sequence[str]:
        """Return each parsed array occurrence's inline comment without private APIs.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlTables

        part = FlextCliUtilitiesTomlTables
        return part.toml_array_item_comments(container, key)

    @staticmethod
    def toml_ensure_path(parent: TOMLDocument | Table, path: Sequence[str]) -> Table:
        """Return a nested table path, creating intermediate tables as needed.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlTables

        part = FlextCliUtilitiesTomlTables
        return part.toml_ensure_path(parent, path)

    @staticmethod
    def toml_ensure_table(parent: TOMLDocument | Table, key: str) -> Table:
        """Return an explicit table child, promoting implicit super-tables when needed.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlTables

        part = FlextCliUtilitiesTomlTables
        return part.toml_ensure_table(parent, key)

    @staticmethod
    def toml_is_aot(value: t.Cli.TomlRuntimeSource) -> TypeIs[AoT]:
        """Return True when the value is a TOML array-of-tables.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlTables

        part = FlextCliUtilitiesTomlTables
        return part.toml_is_aot(value)

    @staticmethod
    def toml_is_table(value: t.Cli.TomlRuntimeSource) -> TypeIs[Table]:
        """Return True when the value is an explicit TOML table.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlTables

        part = FlextCliUtilitiesTomlTables
        return part.toml_is_table(value)

    @staticmethod
    def toml_item_child(container: t.Cli.TomlParent, key: str) -> Item | None:
        """Return a raw TOML item from a container.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlTables

        part = FlextCliUtilitiesTomlTables
        return part.toml_item_child(container, key)

    @staticmethod
    def toml_item_from_json_value(
        value: t.JsonValue, *, sort_keys: bool = False
    ) -> Item:
        """Convert one JSON-compatible value into one TOML runtime value.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlTables

        part = FlextCliUtilitiesTomlTables
        return part.toml_item_from_json_value(value, sort_keys=sort_keys)

    @staticmethod
    def toml_table_child(container: TOMLDocument | Table, key: str) -> Table | None:
        """Return a table child from a TOML container.

        The part documents the rest.

        """
        from flext_cli._utilities._toml import FlextCliUtilitiesTomlTables

        part = FlextCliUtilitiesTomlTables
        return part.toml_table_child(container, key)


class FlextCliUtilitiesToml(
    _FlextCliUtilitiesTomlConversion,
    _FlextCliUtilitiesTomlDocuments,
    _FlextCliUtilitiesTomlMappingWrites,
    _FlextCliUtilitiesTomlPaths,
    _FlextCliUtilitiesTomlStringLists,
    _FlextCliUtilitiesTomlSync,
    _FlextCliUtilitiesTomlTables,
):
    """Public facade for FlextCliUtilitiesToml."""


__all__: list[str] = ["FlextCliUtilitiesToml"]
