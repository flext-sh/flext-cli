"""Generic TOML helpers shared through ``u.Cli.toml_*``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from flext_core import u
from tomlkit.items import Array

from flext_cli import t
from flext_cli._utilities._toml import (
    FlextCliUtilitiesTomlPart01,
    FlextCliUtilitiesTomlPart02,
    FlextCliUtilitiesTomlPart03,
)

if TYPE_CHECKING:
    from tomlkit.items import Table
    from tomlkit.toml_document import TOMLDocument


class FlextCliUtilitiesTomlPart04:
    """Implementation part for FlextCliUtilitiesTomlPart04."""

    @staticmethod
    def toml_sync_value(
        container: TOMLDocument | Table,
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
        container: TOMLDocument | Table,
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
