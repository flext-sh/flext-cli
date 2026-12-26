# AUTO-GENERATED FILE — Regenerate with: make check
"""Compose YAML utilities.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, overload

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path
    from typing import SupportsFloat, SupportsIndex, SupportsInt, TextIO, TypeGuard

    from ruamel.yaml.comments import CommentedMap, CommentedSeq

    from flext_cli import p, t


class _FlextCliUtilitiesYamlConvert:
    """Calls to ``FlextCliUtilitiesYamlConvert``."""

    @staticmethod
    @overload
    def yaml_deep_to_commented(data: CommentedMap) -> CommentedMap: ...

    @staticmethod
    @overload
    def yaml_deep_to_commented(data: CommentedSeq) -> CommentedSeq: ...

    @staticmethod
    @overload
    def yaml_deep_to_commented(data: Mapping[str, t.Cli.YamlValue]) -> CommentedMap: ...

    @staticmethod
    @overload
    def yaml_deep_to_commented(data: t.Cli.YamlScalar) -> t.Cli.YamlScalar: ...

    @staticmethod
    @overload
    def yaml_deep_to_commented(
        data: Mapping[str, t.Cli.YamlValue]
        | Sequence[t.Cli.YamlValue]
        | t.Cli.YamlScalar,
    ) -> t.Cli.YamlNode: ...

    @staticmethod
    def yaml_deep_to_commented(
        data: Mapping[str, t.Cli.YamlValue]
        | Sequence[t.Cli.YamlValue]
        | t.Cli.YamlScalar,
    ) -> t.Cli.YamlNode:
        """Recursively convert plain dict/list into CommentedMap/CommentedSeq.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlConvert

        part = FlextCliUtilitiesYamlConvert
        return part.yaml_deep_to_commented(data)

    @staticmethod
    def yaml_is_sequence(
        value: t.Cli.YamlNode | Sequence[t.Cli.YamlValue],
    ) -> TypeGuard[t.Cli.YamlSequence]:
        """Return True for YAML sequence nodes while keeping strings scalar.

        The part documents the rest.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlConvert

        part = FlextCliUtilitiesYamlConvert
        return part.yaml_is_sequence(value)

    @staticmethod
    def yaml_plain_bool(value: t.Cli.YamlScalar) -> bool:
        """Return *value* as a plain builtin bool (unwrap ruamel subclasses).

        The part documents the rest.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlConvert

        part = FlextCliUtilitiesYamlConvert
        return part.yaml_plain_bool(value)

    @staticmethod
    def yaml_plain_float(value: SupportsFloat | SupportsIndex) -> float:
        """Return *value* as a plain builtin float (unwrap ruamel subclasses).

        The part documents the rest.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlConvert

        part = FlextCliUtilitiesYamlConvert
        return part.yaml_plain_float(value)

    @staticmethod
    def yaml_plain_int(value: SupportsInt | SupportsIndex) -> int:
        """Return *value* as a plain builtin int (unwrap ruamel subclasses).

        The part documents the rest.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlConvert

        part = FlextCliUtilitiesYamlConvert
        return part.yaml_plain_int(value)

    @staticmethod
    def yaml_plain_str(value: t.Cli.YamlScalar) -> str:
        """Return *value* as a plain builtin str (unwrap ruamel subclasses).

        The part documents the rest.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlConvert

        part = FlextCliUtilitiesYamlConvert
        return part.yaml_plain_str(value)

    @staticmethod
    def yaml_to_plain(data: t.Cli.YamlValue) -> t.Cli.YamlValue:
        """Recursively convert ruamel containers into plain Python values.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlConvert

        part = FlextCliUtilitiesYamlConvert
        return part.yaml_to_plain(data)


class _FlextCliUtilitiesYamlEditing:
    """Calls to ``FlextCliUtilitiesYamlEditing``."""

    @staticmethod
    def yaml_add_pre_key_comment(
        node: CommentedMap,
        key: str,
        text: str,
        path: tuple[str, ...] = (),
    ) -> None:
        """Insert one pre-key comment for a key. Idempotent for any input form."""
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEditing

        part = FlextCliUtilitiesYamlEditing
        part.yaml_add_pre_key_comment(node, key, text, path)

    @staticmethod
    def yaml_clear_anchors(node: t.Cli.YamlValue) -> None:
        """Clear ruamel anchors recursively from a YAML value."""
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEditing

        part = FlextCliUtilitiesYamlEditing
        part.yaml_clear_anchors(node)

    @staticmethod
    def yaml_copy_key_comment(
        source: p.Cli.YamlCommentCarrier,
        key: str,
        target: p.Cli.YamlCommentCarrier,
    ) -> None:
        """Copy one key's own comments (pre-key and end-of-line) between maps."""
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEditing

        part = FlextCliUtilitiesYamlEditing
        part.yaml_copy_key_comment(source, key, target)

    @staticmethod
    def yaml_deep_copy_comments(src: t.Cli.YamlNode, dst: t.Cli.YamlNode) -> None:
        """Copy ruamel comments from *src* to *dst* for commented containers."""
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEditing

        part = FlextCliUtilitiesYamlEditing
        part.yaml_deep_copy_comments(src, dst)

    @staticmethod
    def yaml_force_block_style(node: t.Cli.YamlNode) -> None:
        """Force block-style rendering for non-empty commented containers."""
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEditing

        part = FlextCliUtilitiesYamlEditing
        part.yaml_force_block_style(node)

    @staticmethod
    def yaml_overlay_preserving_order(
        base: CommentedMap,
        overlay: Mapping[str, t.Cli.YamlValue] | CommentedMap,
    ) -> None:
        """Overwrite *base* with *overlay*, preserving the original key order.

        The part documents the rest.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEditing

        part = FlextCliUtilitiesYamlEditing
        part.yaml_overlay_preserving_order(base, overlay)


class _FlextCliUtilitiesYamlEngine:
    """Calls to ``FlextCliUtilitiesYamlEngine``."""

    @staticmethod
    def yaml_dump(
        path: Path,
        data: t.JsonMapping | t.JsonValue | t.JsonPayload,
        *,
        sort_keys: bool = False,
        indent: int = 2,
    ) -> p.Result[bool]:
        """Serialize YAML and write it to its declared destination.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_dump(path, data, sort_keys=sort_keys, indent=indent)

    @staticmethod
    def yaml_dump_str(
        data: t.Cli.JsonWriteData,
        *,
        sort_keys: bool = False,
        indent: int = 2,
        allow_unicode: bool = True,
    ) -> str:
        """Serialize validated data through the canonical YAML owner.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_dump_str(
            data, sort_keys=sort_keys, indent=indent, allow_unicode=allow_unicode
        )

    @staticmethod
    def yaml_load_documents(path: Path) -> p.Result[Sequence[t.JsonMapping]]:
        """Read every mapping of a strict YAML document stream file.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_load_documents(path)

    @staticmethod
    def yaml_load_mapping(path: Path) -> t.JsonMapping:
        """Read a required mapping without replacing failures with empty data.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_load_mapping(path)

    @staticmethod
    def yaml_parse(text: str) -> p.Result[t.JsonMapping]:
        """Parse one YAML mapping, rejecting duplicate keys.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_parse(text)

    @staticmethod
    def yaml_parse_documents(text: str) -> p.Result[Sequence[t.JsonMapping]]:
        """Read every mapping in a strict YAML document stream.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_parse_documents(text)

    @staticmethod
    def yaml_roundtrip_dump(data: t.Cli.YamlNode, stream: TextIO) -> p.Result[bool]:
        """Serialize a YAML tree to *stream* -> ``r[bool]``.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_roundtrip_dump(data, stream)

    @staticmethod
    def yaml_roundtrip_dump_text(data: t.Cli.YamlNode) -> p.Result[str]:
        """Serialize a YAML tree to text -> ``r[str]``.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_roundtrip_dump_text(data)

    @staticmethod
    def yaml_roundtrip_load(path: Path) -> p.Result[t.Cli.YamlNode]:
        """Load a YAML file preserving comments/quoting -> ``r[YamlNode]``.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_roundtrip_load(path)

    @staticmethod
    def yaml_roundtrip_load_all_text(
        text: str,
    ) -> p.Result[Sequence[t.Cli.YamlNode]]:
        """Parse every YAML document with one fresh canonical engine.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_roundtrip_load_all_text(text)

    @staticmethod
    def yaml_roundtrip_load_map_text(text: str) -> p.Result[CommentedMap]:
        """Parse YAML text and require a mapping root -> ``r[CommentedMap]``.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_roundtrip_load_map_text(text)

    @staticmethod
    def yaml_roundtrip_load_text(text: str) -> p.Result[t.Cli.YamlNode]:
        """Parse YAML text preserving comments/quoting -> ``r[YamlNode]``.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_roundtrip_load_text(text)

    @staticmethod
    def yaml_safe_load(path: Path) -> p.Result[t.JsonMapping]:
        """Read a YAML mapping through the strict parser.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEngine

        part = FlextCliUtilitiesYamlEngine
        return part.yaml_safe_load(path)


class FlextCliUtilitiesYaml(
    _FlextCliUtilitiesYamlConvert,
    _FlextCliUtilitiesYamlEditing,
    _FlextCliUtilitiesYamlEngine,
):
    """Provide YAML operations through their domain owners."""


__all__: list[str] = ["FlextCliUtilitiesYaml"]
