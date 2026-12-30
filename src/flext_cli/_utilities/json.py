# AUTO-GENERATED FILE — Regenerate with: make check
"""Extracted facade class for json.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from flext_cli import p, t


class _FlextCliUtilitiesJsonCore:
    """Calls to ``FlextCliUtilitiesJsonCore``."""

    @staticmethod
    def json_as_mapping(
        value: t.Cli.JsonWriteData | t.JsonValue,
    ) -> t.JsonMapping:
        """Normalize any JSON-compatible value into a mapping.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonCore

        part = FlextCliUtilitiesJsonCore
        return part.json_as_mapping(value)

    @staticmethod
    def json_as_sequence(
        value: t.Cli.JsonWriteData | t.JsonValue | None,
    ) -> Sequence[t.JsonValue]:
        """Normalize any JSON-compatible value into a JSON sequence.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonCore

        part = FlextCliUtilitiesJsonCore
        return part.json_as_sequence(value)

    @staticmethod
    def json_dumps(
        value: t.JsonValue,
        *,
        sort_keys: bool = False,
        indent: int | None = None,
    ) -> p.Result[str]:
        """Serialize a JSON-compatible value to a string via canonical adapters.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonCore

        part = FlextCliUtilitiesJsonCore
        return part.json_dumps(value, sort_keys=sort_keys, indent=indent)

    @staticmethod
    def json_loads(
        raw: str | bytes,
        *,
        reject_duplicate_keys: bool = False,
    ) -> p.Result[t.JsonValue]:
        """Parse a JSON-encoded string/bytes into a JSON-compatible value.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonCore

        part = FlextCliUtilitiesJsonCore
        return part.json_loads(raw, reject_duplicate_keys=reject_duplicate_keys)

    @staticmethod
    def json_parse(
        text: str,
        *,
        reject_duplicate_keys: bool = False,
    ) -> p.Result[t.JsonValue]:
        """Parse a JSON string into a validated JsonValue.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonCore

        part = FlextCliUtilitiesJsonCore
        return part.json_parse(text, reject_duplicate_keys=reject_duplicate_keys)

    @staticmethod
    def json_read(path: Path) -> p.Result[t.JsonMapping]:
        """Read and parse a JSON file.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonCore

        part = FlextCliUtilitiesJsonCore
        return part.json_read(path)

    @staticmethod
    def json_sort_keys(data: t.JsonValue) -> t.JsonValue:
        """Recursively sort dictionary keys in a JSON structure.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonCore

        part = FlextCliUtilitiesJsonCore
        return part.json_sort_keys(data)

    @staticmethod
    def json_write(
        path: Path,
        payload: t.JsonValue | t.JsonPayload | t.JsonMapping,
        options: p.Cli.JsonWriteOptions | None = None,
    ) -> p.Result[bool]:
        """Atomically publish a Pydantic-serializable payload as a JSON file.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonCore

        part = FlextCliUtilitiesJsonCore
        return part.json_write(path, payload, options)

    @staticmethod
    def normalize_json_value(item: t.Cli.JsonWriteData) -> t.JsonValue:
        """Normalize any runtime value to JSON-compatible output (Pydantic-native).

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonCore

        part = FlextCliUtilitiesJsonCore
        return part.normalize_json_value(item)


class _FlextCliUtilitiesJsonNavigate:
    """Calls to ``FlextCliUtilitiesJsonNavigate``."""

    @staticmethod
    def json_as_mapping_list(
        value: t.JsonPayload | None,
    ) -> Sequence[t.JsonMapping]:
        """Normalize any JSON-compatible value into a list of mappings.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonNavigate

        part = FlextCliUtilitiesJsonNavigate
        return part.json_as_mapping_list(value)

    @staticmethod
    def json_deep_mapping(data: t.JsonMapping, *keys: str) -> t.JsonMapping:
        """Navigate nested mappings and normalize the final node as mapping.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonNavigate

        part = FlextCliUtilitiesJsonNavigate
        return part.json_deep_mapping(data, *keys)

    @staticmethod
    def json_deep_mapping_list(
        data: t.JsonMapping,
        *keys: str,
    ) -> Sequence[t.JsonMapping]:
        """Navigate nested mappings and normalize the final node as mapping list.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonNavigate

        part = FlextCliUtilitiesJsonNavigate
        return part.json_deep_mapping_list(data, *keys)

    @staticmethod
    def json_get_str_key(
        mapping: t.JsonMapping,
        key: str,
        *,
        default: str = "",
        case: str | None = None,
    ) -> str:
        """Extract and normalize a string key from a mapping.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonNavigate

        part = FlextCliUtilitiesJsonNavigate
        return part.json_get_str_key(mapping, key, default=default, case=case)

    @staticmethod
    def json_nested_int(data: t.JsonMapping, *keys: str, default: int = 0) -> int:
        """Extract an integer from a nested mapping path.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonNavigate

        part = FlextCliUtilitiesJsonNavigate
        return part.json_nested_int(data, *keys, default=default)

    @staticmethod
    def json_pick_bool(data: t.JsonMapping, key: str, *, default: bool = False) -> bool:
        """Extract a boolean value from mapping with string/int coercion.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonNavigate

        part = FlextCliUtilitiesJsonNavigate
        return part.json_pick_bool(data, key, default=default)

    @staticmethod
    def json_pick_int(data: t.JsonMapping, key: str, default: int = 0) -> int:
        """Extract an integer value from mapping with safe coercion.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonNavigate

        part = FlextCliUtilitiesJsonNavigate
        return part.json_pick_int(data, key, default)

    @staticmethod
    def json_pick_str(data: t.JsonMapping, key: str, default: str = "") -> str:
        """Extract a string value from mapping with safe coercion.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonNavigate

        part = FlextCliUtilitiesJsonNavigate
        return part.json_pick_str(data, key, default)

    @staticmethod
    def json_walk_path(data: t.JsonMapping, keys: Sequence[str]) -> t.JsonValue | None:
        """Walk validated JSON mappings and validate only the selected leaf.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._json import FlextCliUtilitiesJsonNavigate

        part = FlextCliUtilitiesJsonNavigate
        return part.json_walk_path(data, keys)


class FlextCliUtilitiesJson(_FlextCliUtilitiesJsonCore, _FlextCliUtilitiesJsonNavigate):
    """Facade for json."""


__all__: list[str] = ["FlextCliUtilitiesJson"]
