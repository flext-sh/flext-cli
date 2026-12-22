"""Generic TOML helpers shared through ``u.Cli.toml_*``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import tomllib
from collections.abc import Sequence
from typing import TYPE_CHECKING

import tomlkit
from flext_core import r
from tomlkit.container import OutOfOrderTableProxy
from tomlkit.exceptions import KeyAlreadyPresent
from tomlkit.items import Item
from tomlkit.toml_document import TOMLDocument

import flext_cli
from flext_cli import _utilities, t
from flext_cli._utilities import _toml

if TYPE_CHECKING:
    from tomlkit.items import AoT, Array, Table

    from flext_cli import p


class FlextCliUtilitiesTomlConversion:
    """Converts between TOML values and native mappings."""

    @staticmethod
    def toml_as_mapping(value: t.Cli.TomlMappingSource | None) -> t.JsonMapping | None:
        """Validate a TOML mapping once and retain its typed plain dictionary.

        Returns:
            The resulting ``t.JsonMapping | None``.

        """
        normalized = FlextCliUtilitiesTomlConversion.toml_unwrap_item(value)
        if not isinstance(normalized, dict):
            return None
        return normalized

    @staticmethod
    def toml_unwrap_item(
        value: t.Cli.TomlMappingSource | t.JsonValue | None,
    ) -> t.JsonValue:
        """Unwrap native TOML and validate its exact JSON-compatible value.

        JSON null remains ``None``. Unsupported byte and timestamp values raise
        Pydantic's ``ValidationError`` instead of being converted to strings.

        Returns:
            The resulting JSON-compatible value.

        """
        return (
            _utilities.FlextCliUtilitiesConversion
        ).JSON_VALUE_ADAPTER.validate_python(
            value.unwrap()
            if isinstance(value, TOMLDocument | Item | OutOfOrderTableProxy)
            else value,
            strict=True,
        )

    @staticmethod
    def toml_as_string_list(value: t.Cli.TomlStringListSource | None) -> Sequence[str]:
        """Normalize a TOML array into a string sequence.

        Returns:
            The resulting ``Sequence[str]``.

        """
        normalized: t.Cli.TomlStringListSource | None = (
            value.unwrap() if isinstance(value, TOMLDocument | Item) else value
        )
        if normalized is None or isinstance(normalized, str | bytes):
            return ()
        if not isinstance(normalized, Sequence):
            return ()
        # NOTE (multi-agent): String sequences are immutable at this boundary.
        return tuple(str(item) for item in normalized)

    @staticmethod
    def toml_string_list_change(
        current: Sequence[str],
        expected: Sequence[str],
        *,
        sort_values: bool,
    ) -> list[str] | None:
        """Return the normalized expected string list when it differs.

        Returns:
            The normalized expected values, or ``None`` when ``current``
            already holds them.

        """
        normalized_expected = sorted(expected) if sort_values else [*expected]
        normalized_current = sorted(current) if sort_values else [*current]
        if normalized_current == normalized_expected:
            return None
        return normalized_expected

    @staticmethod
    def toml_array(items: Sequence[str]) -> Array:
        """Create a multiline TOML array.

        Returns:
            The resulting ``Array``.

        """
        array = tomlkit.array()
        for item in items:
            array.add_line(item)
        return array.multiline(multiline=True)

    @staticmethod
    def toml_document() -> TOMLDocument:
        """Create a new TOML document.

        Returns:
            The resulting ``TOMLDocument``.

        """
        return tomlkit.document()

    @staticmethod
    def toml_table(*, super_table: bool = False) -> Table:
        """Create a new TOML table (``super_table`` for a dotted parent table).

        Returns:
            The resulting ``Table``.

        """
        return tomlkit.table(is_super_table=True) if super_table else tomlkit.table()

    @staticmethod
    def toml_aot() -> AoT:
        """Create a new TOML array-of-tables.

        Returns:
            The resulting ``AoT``.

        """
        return tomlkit.aot()

    @staticmethod
    def toml_parse_text(text: str) -> TOMLDocument | None:
        """Parse TOML text, returning ``None`` on invalid input.

        Returns:
            The resulting ``TOMLDocument | None``.

        """
        parsed: TOMLDocument | None
        try:
            parsed = tomlkit.parse(text)
        except (KeyAlreadyPresent, *flext_cli.c.EXC_TYPE_VALIDATION):
            parsed = None
        return parsed

    @staticmethod
    def toml_dumps(doc: TOMLDocument) -> str:
        """Serialize a TOML document to text (round-trip preserving).

        Returns:
            The resulting ``str``.

        """
        return tomlkit.dumps(doc)

    @staticmethod
    def toml_mapping_from_text(text: str) -> t.JsonMapping | None:
        """Parse TOML text into one validated plain mapping.

        Returns:
            The resulting ``t.JsonMapping | None``.

        """
        parsed = FlextCliUtilitiesTomlConversion.toml_mapping_from_text_result(text)
        return parsed.value if parsed.success else None

    @staticmethod
    def toml_mapping_from_text_result(text: str) -> p.Result[t.JsonMapping]:
        """Parse TOML text while retaining the native failure and its location.

        Returns:
            The validated mapping or the original TOML parsing failure.

        """
        try:
            loaded = tomllib.loads(text)
        except tomllib.TOMLDecodeError as exc:
            return r[t.JsonMapping].fail(str(exc), exception=exc)
        return r[t.JsonMapping].ok(
            (
                _utilities.FlextCliUtilitiesConversion
            ).JSON_MAPPING_ADAPTER.validate_python(loaded),
        )

    @staticmethod
    def toml_document_from_mapping(mapping: t.JsonMapping) -> TOMLDocument:
        """Build one TOML document from a validated plain mapping.

        Returns:
            The resulting ``TOMLDocument``.

        """
        document = FlextCliUtilitiesTomlConversion.toml_document()
        for key, value in mapping.items():
            document[key] = (
                _toml.FlextCliUtilitiesTomlTables
            ).toml_item_from_json_value(value)
        return document


__all__: list[str] = ["FlextCliUtilitiesTomlConversion"]
