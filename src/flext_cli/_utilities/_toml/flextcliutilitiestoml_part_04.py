"""Generic TOML helpers shared through ``u.Cli.toml_*``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from copy import deepcopy
from itertools import starmap

from flext_core import u
from tomlkit.container import OutOfOrderTableProxy
from tomlkit.items import Array, InlineTable, Table
from tomlkit.toml_document import TOMLDocument

from flext_cli import t
from flext_cli._utilities import FlextCliUtilitiesConversion
from flext_cli._utilities._toml import (
    FlextCliUtilitiesTomlPart01,
    FlextCliUtilitiesTomlPart02,
    FlextCliUtilitiesTomlPart03,
)


class FlextCliUtilitiesTomlPart04:
    """Implementation part for FlextCliUtilitiesTomlPart04."""

    @staticmethod
    def toml_sync_document_values(
        document: TOMLDocument | Table | InlineTable,
        payload: t.JsonMapping,
        *,
        prune: bool = False,
    ) -> None:
        """Synchronize native TOML values while preserving unchanged source items.

        Validate the complete JSON payload and TOML conversion before mutation.
        Absent keys remain untouched; prune=True removes them recursively. The
        root must be a stable document or table. Fragmented child views are read
        again from that root before every mutation; a proxy is not a valid root.
        Native conversion and validation errors propagate unchanged.
        """
        validated = FlextCliUtilitiesConversion.JSON_MAPPING_ADAPTER.validate_python(
            payload,
            strict=True,
        )
        FlextCliUtilitiesTomlPart01.toml_document_from_mapping(validated)
        current = FlextCliUtilitiesConversion.JSON_MAPPING_ADAPTER.validate_python(
            document.unwrap(),
            strict=True,
        )
        FlextCliUtilitiesTomlPart04._sync_document_values(
            document, (), validated, current, prune=prune
        )

    @staticmethod
    def _toml_slot(
        document: TOMLDocument | Table | InlineTable,
        path: Sequence[str],
        key: str,
    ) -> tuple[t.Cli.TomlParent, str]:
        """Resolve the mutable container and native key for one path entry.

        Inline tables keep dotted keys as flat native keys, so a nested path
        inside one is folded back to its dotted form instead of walking an
        immutable namespace view.

        Returns:
            The container holding the key and the native key to act on.

        Raises:
            TypeError: If a path component no longer identifies a native table.

        """
        parent: t.Cli.TomlParent = document
        for index, part in enumerate(path):
            if isinstance(parent, InlineTable):
                own = parent.get(part)
                if isinstance(own, OutOfOrderTableProxy):
                    if index + 1 < len(path):
                        return parent, ".".join((*path[index:], key))
                    return parent, part
            child: object = parent[part]
            if not isinstance(child, Table | InlineTable | OutOfOrderTableProxy):
                msg = f"TOML sync path is not a table: {part}"
                raise TypeError(msg)
            parent = child
        return parent, key

    @staticmethod
    def _delete_toml_key(
        document: TOMLDocument | Table | InlineTable,
        path: tuple[str, ...],
        key: str,
    ) -> None:
        """Delete one key, expanding a dotted-prefix key in an inline table."""
        container, native_key = FlextCliUtilitiesTomlPart04._toml_slot(
            document, path, key
        )
        if native_key in container:
            del container[native_key]
            return
        for name in tuple(container):
            if name == native_key or name.startswith(f"{native_key}."):
                del container[name]

    @staticmethod
    def _sync_document_values(
        document: TOMLDocument | Table | InlineTable,
        path: tuple[str, ...],
        payload: t.JsonMapping,
        current: t.JsonMapping,
        *,
        prune: bool,
    ) -> None:
        """Apply validated values without retaining invalidated native views."""
        if prune:
            for key in current:
                if key not in payload:
                    FlextCliUtilitiesTomlPart04._delete_toml_key(document, path, key)
        for key, value in payload.items():
            current_value = current.get(key)
            parent, native_key = FlextCliUtilitiesTomlPart04._toml_slot(
                document, path, key
            )
            child: object = parent.get(native_key)
            if (
                isinstance(parent, InlineTable)
                and isinstance(child, OutOfOrderTableProxy)
                and isinstance(value, Mapping)
                and isinstance(current_value, Mapping)
            ):
                merged = FlextCliUtilitiesTomlPart04._merged_mapping(
                    current_value, value, prune=prune
                )
                if not FlextCliUtilitiesTomlPart04._toml_values_equal(
                    current_value, merged
                ):
                    del parent[native_key]
                    parent[native_key] = merged
                continue
            if isinstance(value, Mapping) and isinstance(current_value, Mapping):
                FlextCliUtilitiesTomlPart04._sync_document_values(
                    document, (*path, key), value, current_value, prune=prune
                )
            elif not FlextCliUtilitiesTomlPart04._toml_values_equal(
                current_value, value
            ):
                FlextCliUtilitiesTomlPart04._sync_leaf(
                    document, path, key, value, (parent, native_key, child)
                )

    @staticmethod
    def _sync_leaf(
        document: TOMLDocument | Table | InlineTable,
        path: tuple[str, ...],
        key: str,
        value: t.JsonValue,
        slot: tuple[t.Cli.TomlParent, str, object],
    ) -> None:
        """Apply one non-equal leaf value in its native container."""
        parent, native_key, child = slot
        if (
            isinstance(child, Array)
            and isinstance(value, list)
            and all(isinstance(item, str) for item in child)
            and all(isinstance(item, str) for item in value)
        ):
            FlextCliUtilitiesTomlPart04.toml_sync_string_list(
                parent,
                native_key,
                tuple(item for item in value if isinstance(item, str)),
            )
        elif isinstance(parent, OutOfOrderTableProxy) and isinstance(
            child, Table | InlineTable | OutOfOrderTableProxy
        ):
            FlextCliUtilitiesTomlPart04._replace_fragment_child(
                document, path, key, value
            )
        else:
            parent[native_key] = value

    @staticmethod
    def _replace_fragment_child(
        document: TOMLDocument | Table | InlineTable,
        path: tuple[str, ...],
        key: str,
        value: t.JsonValue,
    ) -> None:
        """Replace a child of a fragmented table without collapsing siblings.

        A fresh assignment through an ``OutOfOrderTableProxy`` rewrites the
        whole fragment set, dropping sibling tables. Rebuild only the owning
        table from its unwrapped mapping, preserving every other key.

        Raises:
            TypeError: If the path no longer identifies a fragmented table.

        """
        container: TOMLDocument | Table | InlineTable = document
        for index, part in enumerate(path):
            child: object = container[part]
            if isinstance(child, OutOfOrderTableProxy):
                mapping: dict[str, t.JsonValue] = deepcopy(child.unwrap())
                node: dict[str, t.JsonValue] = mapping
                for nested in path[index + 1 :]:
                    nested_value = node[nested]
                    if not isinstance(nested_value, dict):
                        msg = f"TOML sync path is not a table: {nested}"
                        raise TypeError(msg)
                    node = nested_value
                node[key] = value
                container[part] = mapping
                return
            if not isinstance(child, Table | InlineTable):
                msg = f"TOML sync path is not a table: {part}"
                raise TypeError(msg)
            container = child
        msg = f"TOML sync path is not fragmented: {key}"
        raise TypeError(msg)

    @staticmethod
    def _merged_mapping(
        current: t.JsonMapping,
        payload: t.JsonMapping,
        *,
        prune: bool,
    ) -> dict[str, t.JsonValue]:
        """Merge one payload subtree over a mapping, honoring prune semantics.

        Returns:
            The merged mapping with the same nesting rules as the document sync.

        """
        merged: dict[str, t.JsonValue] = {
            key: value for key, value in current.items() if not prune
        }
        for key, value in payload.items():
            current_value = current.get(key)
            if isinstance(value, Mapping) and isinstance(current_value, Mapping):
                merged[key] = FlextCliUtilitiesTomlPart04._merged_mapping(
                    current_value, value, prune=prune
                )
            else:
                merged[key] = value
        return merged

    @staticmethod
    def _toml_values_equal(current: t.JsonValue, expected: t.JsonValue) -> bool:
        """Compare TOML scalar kinds through nested array and table values.

        Returns:
            Whether the values and every nested native kind are identical.

        """
        if not u.same_type(current, expected):
            return False
        if isinstance(current, dict) and isinstance(expected, dict):
            return current.keys() == expected.keys() and all(
                FlextCliUtilitiesTomlPart04._toml_values_equal(
                    current[key], expected[key]
                )
                for key in current
            )
        if isinstance(current, list) and isinstance(expected, list):
            return len(current) == len(expected) and all(
                starmap(
                    FlextCliUtilitiesTomlPart04._toml_values_equal,
                    zip(current, expected, strict=True),
                )
            )
        return current == expected

    @staticmethod
    def toml_sync_value(
        container: t.Cli.TomlParent,
        key: str,
        expected: t.JsonValue,
    ) -> bool:
        """Synchronize a scalar TOML value; return True if mutated.

        Returns:
            The resulting ``bool``.

        """
        current = FlextCliUtilitiesTomlPart03.toml_value(container, key)
        if current == expected:
            return False
        container[key] = expected
        return True

    @staticmethod
    def toml_sync_string_list(
        container: t.Cli.TomlParent,
        key: str,
        expected: Sequence[str],
        *,
        sort_values: bool = False,
    ) -> bool:
        """Synchronize a TOML string-array value; return True if mutated.

        Existing arrays retain native comments by position when values change.

        Returns:
            The resulting ``bool``.

        """
        normalized_expected = FlextCliUtilitiesTomlPart01.toml_string_list_change(
            FlextCliUtilitiesTomlPart01.toml_as_string_list(
                FlextCliUtilitiesTomlPart03.toml_value(container, key),
            ),
            expected,
            sort_values=sort_values,
        )
        if normalized_expected is None:
            return False
        original = FlextCliUtilitiesTomlPart02.toml_item_child(container, key)
        if isinstance(original, Array):
            for index, value in enumerate(normalized_expected[: len(original)]):
                if original[index] != value:
                    original[index] = value
            if len(original) > len(normalized_expected):
                del original[len(normalized_expected) :]
            elif len(original) < len(normalized_expected):
                original.add_line(*normalized_expected[len(original) :])
            return True
        container[key] = FlextCliUtilitiesTomlPart01.toml_array(normalized_expected)
        return True

    @staticmethod
    def toml_mapping_remove_key_if_present(
        container: t.MutableJsonMapping,
        key: str,
    ) -> bool:
        """Remove one plain mapping key when it exists; return True if removed.

        Returns:
            The resulting ``bool``.

        """
        if key not in container:
            return False
        del container[key]
        return True

    @staticmethod
    def toml_mapping_sync_value(
        container: t.MutableJsonMapping,
        key: str,
        expected: t.JsonValue,
    ) -> bool:
        """Synchronize a scalar/structured plain TOML value; return True if mutated.

        Returns:
            The resulting ``bool``.

        """
        current: t.JsonValue = u.normalize_to_json_value(container.get(key, None))
        normalized_expected: t.JsonValue = u.normalize_to_json_value(expected)
        if current == normalized_expected:
            return False
        container[key] = normalized_expected
        return True

    @staticmethod
    def toml_mapping_merge_string_list(
        container: t.MutableJsonMapping,
        key: str,
        required: Sequence[str],
    ) -> bool:
        """Merge required values into a plain string-list; return True if mutated.

        Returns:
            The resulting ``bool``.

        """
        current = FlextCliUtilitiesTomlPart01.toml_as_string_list(
            container.get(key, None),
        )
        merged = sorted({*current, *required})
        if list(current) == merged:
            return False
        normalized_list: t.JsonValueList = list(merged)
        container[key] = normalized_list
        return True


__all__: list[str] = ["FlextCliUtilitiesTomlPart04"]
