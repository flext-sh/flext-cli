"""Generic TOML helpers shared through ``u.Cli.toml_*``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_cli import t
from flext_cli._utilities import _toml

if TYPE_CHECKING:
    from collections.abc import Sequence


class FlextCliUtilitiesTomlStringLists:
    """Synchronizes mapping string lists."""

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
            The resulting ``bool``.

        """
        normalized_expected = (
            _toml.FlextCliUtilitiesTomlConversion.toml_string_list_change(
                (_toml.FlextCliUtilitiesTomlConversion).toml_as_string_list(
                    container.get(key, None)
                ),
                expected,
                sort_values=sort_values,
            )
        )
        if normalized_expected is None:
            return False
        normalized_list: t.JsonValueList = list(normalized_expected)
        container[key] = normalized_list
        return True

    @staticmethod
    def toml_dot_path(*parts: str) -> str:
        """Build one dotted TOML path from non-empty segments.

        Returns:
            The resulting ``str``.

        """
        return ".".join(part for part in parts if part)


__all__: list[str] = ["FlextCliUtilitiesTomlStringLists"]
