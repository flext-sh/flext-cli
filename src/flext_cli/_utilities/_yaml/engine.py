"""Strict and round-trip YAML operations behind ``u.Cli.yaml_*``.

Builds fresh comment-preserving ``ruamel.yaml`` engines per load/dump call
(plug-in discovery runs once per process) and owns the ``r[T]`` load/dump
operations. Composed into ``FlextCliUtilitiesYaml`` via MRO in ``yaml.py``.

NOTE (multi-agent): flext-xps6d (ai-hub aihub-uy6hl) — ``YAML()`` scans
``site-packages/ruamel/yaml/*/__plug_in__.py`` on every construction. The
scan result is immutable for the process, so the engine discovers it once
and only the per-call instance stays fresh.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import io
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, ClassVar, override

import ruamel.yaml
from flext_core import u
from ruamel.yaml.comments import CommentedMap
from ruamel.yaml.error import YAMLError

from flext_cli import c, e, r, t
from flext_cli._utilities import FlextCliUtilitiesConversion, FlextCliUtilitiesJson
from flext_cli._utilities._yaml import FlextCliUtilitiesYamlConvert

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path
    from typing import TextIO

    from flext_cli import p


class FlextCliUtilitiesYamlEngine(FlextCliUtilitiesYamlConvert):
    """Strict reading, serialization and comment-preserving YAML editing.

    Loading and dumping return ``r[T]`` so parse and validation failures
    propagate as typed failures, never as silent defaults.
    """

    class _RoundtripYaml(ruamel.yaml.YAML):
        """``ruamel.yaml.YAML`` whose plug-in directory scan runs once per process."""

        _official_plug_ins: ClassVar[tuple[str, ...] | None] = None

        @override
        def official_plug_ins(self) -> list[str]:
            """Return the plug-in modules ruamel discovered on first construction.

            Concurrent first calls may both scan; they store the same immutable
            tuple, so no lock is needed.

            Returns:
                A fresh list of the discovered plug-in module paths.

            """
            cls = type(self)
            if cls._official_plug_ins is None:
                cls._official_plug_ins = tuple(super().official_plug_ins())
            return list(cls._official_plug_ins)

    @staticmethod
    def _roundtrip_yaml() -> p.Cli.YamlRoundtripEngine:
        """Build a fresh comment/quote-preserving round-trip engine.

        A new instance per call keeps load/dump operations thread-safe: ruamel
        stores mutable parser state on the instance while parsing. Only the
        process-wide plug-in discovery is reused. The returned surface is
        returned through the typed ``p.Cli.YamlRoundtripEngine`` contract,
        which ``ruamel.yaml.YAML`` satisfies structurally.

        Returns:
            The resulting ``p.Cli.YamlRoundtripEngine``.

        """
        yaml = FlextCliUtilitiesYamlEngine._RoundtripYaml()
        yaml.preserve_quotes = True
        yaml.width = 4096
        yaml.indent(mapping=2, sequence=4, offset=2)
        return yaml

    @staticmethod
    def yaml_roundtrip_load(path: Path) -> p.Result[t.Cli.YamlNode]:
        """Load a YAML file preserving comments/quoting -> ``r[YamlNode]``.

        Returns:
            The resulting ``p.Result[t.Cli.YamlNode]``.

        """
        if not path.is_file():
            return r[t.Cli.YamlNode].fail(
                c.Cli.YAML_ERR_NOT_FOUND_FMT.format(path=path)
            )

        def produce() -> t.Cli.YamlValue:
            with path.open("r", encoding=c.DEFAULT_ENCODING) as fh:
                return FlextCliUtilitiesYamlEngine._roundtrip_yaml().load(fh)

        try:
            return FlextCliUtilitiesYamlEngine._load_node(produce)
        except OSError as exc:
            return r[t.Cli.YamlNode].fail(f"YAML read error: {exc}", exception=exc)

    @staticmethod
    def _load_node(
        produce: Callable[[], t.Cli.YamlValue],
    ) -> p.Result[t.Cli.YamlNode]:
        """Load, coerce, and validate one YAML document through the engine.

        Returns:
            The resulting ``p.Result[t.Cli.YamlNode]``.

        """
        try:
            node = FlextCliUtilitiesYamlEngine._yaml_coerce_node(produce())
        except YAMLError as exc:
            return r[t.Cli.YamlNode].fail(f"YAML parse error: {exc}", exception=exc)
        except TypeError as exc:
            return r[t.Cli.YamlNode].fail(f"YAML content error: {exc}", exception=exc)
        if node is None:
            return r[t.Cli.YamlNode].fail("YAML document is empty (no content)")
        return r[t.Cli.YamlNode].ok(node)

    @staticmethod
    def yaml_roundtrip_load_text(text: str) -> p.Result[t.Cli.YamlNode]:
        """Parse YAML text preserving comments/quoting -> ``r[YamlNode]``.

        Returns:
            The resulting ``p.Result[t.Cli.YamlNode]``.

        """
        return FlextCliUtilitiesYamlEngine._load_node(
            lambda: FlextCliUtilitiesYamlEngine._roundtrip_yaml().load(text),
        )

    @staticmethod
    def yaml_roundtrip_load_all_text(
        text: str,
    ) -> p.Result[Sequence[t.Cli.YamlNode]]:
        """Parse every YAML document with one fresh canonical engine.

        Returns:
            The complete document sequence, or the original parsing failure.

        """
        try:
            engine = FlextCliUtilitiesYamlEngine._roundtrip_yaml()
            nodes = tuple(
                FlextCliUtilitiesYamlEngine._yaml_coerce_node(value)
                for value in engine.load_all(text)
            )
        except YAMLError as exc:
            return r[Sequence[t.Cli.YamlNode]].fail(
                f"YAML parse error: {exc}", exception=exc
            )
        except TypeError as exc:
            return r[Sequence[t.Cli.YamlNode]].fail(
                f"YAML content error: {exc}", exception=exc
            )
        return r[Sequence[t.Cli.YamlNode]].ok(nodes)

    @staticmethod
    def yaml_roundtrip_load_map_text(text: str) -> p.Result[CommentedMap]:
        """Parse YAML text and require a mapping root -> ``r[CommentedMap]``.

        Returns:
            The resulting ``p.Result[CommentedMap]``.

        """
        loaded = FlextCliUtilitiesYamlEngine.yaml_roundtrip_load_text(text)
        if not loaded.success:
            return r[CommentedMap].from_failure(loaded)
        node = loaded.unwrap()
        if not isinstance(node, CommentedMap):
            return r[CommentedMap].fail("YAML text: YAML document must be a mapping")
        return r[CommentedMap].ok(node)

    @staticmethod
    def yaml_roundtrip_dump(data: t.Cli.YamlNode, stream: TextIO) -> p.Result[bool]:
        """Serialize a YAML tree to *stream* -> ``r[bool]``.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        try:
            FlextCliUtilitiesYamlEngine._roundtrip_yaml().dump(data, stream)
        except (OSError, YAMLError, TypeError, ValueError) as exc:
            return r[bool].fail(f"YAML dump error: {exc}", exception=exc)
        return r[bool].ok(value=True)

    @staticmethod
    def yaml_roundtrip_dump_text(data: t.Cli.YamlNode) -> p.Result[str]:
        """Serialize a YAML tree to text -> ``r[str]``.

        Returns:
            The resulting ``p.Result[str]``.

        """
        buffer = io.StringIO()
        dumped = FlextCliUtilitiesYamlEngine.yaml_roundtrip_dump(data, buffer)
        if not dumped.success:
            return r[str].from_failure(dumped)
        return r[str].ok(buffer.getvalue())

    @staticmethod
    def yaml_safe_load(path: Path) -> p.Result[t.JsonMapping]:
        """Read a YAML mapping through the strict parser.

        Returns:
            The parsed mapping, or the parser's failure prefixed by ``path``.

        """
        if not path.is_file():
            return r[t.JsonMapping].fail(c.Cli.YAML_ERR_NOT_FOUND_FMT.format(path=path))
        return FlextCliUtilitiesYamlEngine.yaml_parse(
            path.read_text(encoding=c.DEFAULT_ENCODING)
        ).map_error(lambda error: f"{path}: {error}")

    @staticmethod
    def yaml_load_documents(path: Path) -> p.Result[Sequence[t.JsonMapping]]:
        """Read every mapping of a strict YAML document stream file.

        Returns:
            The validated documents in their original order, or the parser's
            failure prefixed by ``path``.

        """
        if not path.is_file():
            return r[Sequence[t.JsonMapping]].fail(
                c.Cli.YAML_ERR_NOT_FOUND_FMT.format(path=path)
            )
        return FlextCliUtilitiesYamlEngine.yaml_parse_documents(
            path.read_text(encoding=c.DEFAULT_ENCODING)
        ).map_error(lambda error: f"{path}: {error}")

    @staticmethod
    def yaml_parse(text: str) -> p.Result[t.JsonMapping]:
        """Parse one YAML mapping, rejecting duplicate keys.

        A plain read keeps no comments, so it uses the strict one-way loader,
        never the comment-preserving round-trip engine.

        Returns:
            The validated mapping, or the original parsing failure.

        """
        loaded = u.Yaml.unique_key_load_all(text)
        if loaded.failure:
            return r[t.JsonMapping].from_failure(loaded)
        if len(loaded.value) > 1:
            return r[t.JsonMapping].fail(
                f"YAML parse error: expected one document, got {len(loaded.value)}"
            )
        document = loaded.value[0] if loaded.value else None
        if document is None:
            return r[t.JsonMapping].fail("YAML document is empty (no content)")
        if not isinstance(document, Mapping):
            return r[t.JsonMapping].fail("YAML text: YAML document must be a mapping")
        return r[t.JsonMapping].ok(
            FlextCliUtilitiesConversion.YAML_DICT_ADAPTER.validate_python(document)
        )

    @staticmethod
    def yaml_parse_documents(text: str) -> p.Result[Sequence[t.JsonMapping]]:
        """Read every mapping in a strict YAML document stream.

        Returns:
            The validated documents in their original order.

        """
        loaded = u.Yaml.unique_key_load_all(text)
        if loaded.failure:
            return r[Sequence[t.JsonMapping]].from_failure(loaded)
        try:
            documents = tuple(
                FlextCliUtilitiesConversion.YAML_DICT_ADAPTER.validate_python(value)
                for value in loaded.value
            )
        except c.ValidationError as exc:
            return r[Sequence[t.JsonMapping]].fail(
                c.Cli.YAML_ERR_VALIDATION_FMT.format(error=e.error_text(exc)),
                exception=exc,
            )
        return r[Sequence[t.JsonMapping]].ok(documents)

    @staticmethod
    def yaml_load_mapping(path: Path) -> t.JsonMapping:
        """Read a required mapping without replacing failures with empty data.

        Returns:
            The validated mapping.

        """
        return FlextCliUtilitiesYamlEngine.yaml_safe_load(path).unwrap()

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
            Success after the complete write.

        """
        serialized = FlextCliUtilitiesYamlEngine.yaml_dump_str(
            data, sort_keys=sort_keys, indent=indent
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(serialized, encoding=c.DEFAULT_ENCODING)
        return r[bool].ok(value=True)

    @staticmethod
    def yaml_dump_str(
        data: t.Cli.JsonWriteData,
        *,
        sort_keys: bool = False,
        indent: int = 2,
        allow_unicode: bool = True,
    ) -> str:
        """Serialize validated data through the canonical YAML owner.

        Set ``allow_unicode=False`` to preserve Unicode line separators when a
        consumer indents the document with line-oriented text operations.

        Returns:
            The serialized YAML document.

        """
        return u.Yaml.safe_dump(
            FlextCliUtilitiesJson.normalize_json_value(data),
            default_flow_style=False,
            sort_keys=sort_keys,
            allow_unicode=allow_unicode,
            indent=indent,
        )


__all__: list[str] = ["FlextCliUtilitiesYamlEngine"]
