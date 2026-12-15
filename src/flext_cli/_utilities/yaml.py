"""Extracted facade class for yaml.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

from flext_core import r, u

import flext_cli
from flext_cli import _utilities
from flext_cli._utilities import FlextCliUtilitiesConversion
from flext_cli._utilities._yaml import FlextCliUtilitiesYamlEditing

if TYPE_CHECKING:
    from pathlib import Path

    from flext_cli import p


class FlextCliUtilitiesYaml(
    FlextCliUtilitiesYamlEditing,
):
    """Provide strict YAML reading, serialization and round-trip editing."""

    @staticmethod
    def yaml_safe_load(path: Path) -> p.Result[flext_cli.t.JsonMapping]:
        """Read a YAML mapping through the strict parser.

        Returns:
            The parsed mapping, or the parser's failure prefixed by ``path``.

        """
        if not path.is_file():
            return r[flext_cli.t.JsonMapping].fail(
                flext_cli.c.Cli.YAML_ERR_NOT_FOUND_FMT.format(path=path)
            )
        return FlextCliUtilitiesYaml.yaml_parse(
            path.read_text(encoding=flext_cli.c.DEFAULT_ENCODING)
        ).map_error(lambda error: f"{path}: {error}")

    @staticmethod
    def yaml_load_documents(path: Path) -> p.Result[Sequence[flext_cli.t.JsonMapping]]:
        """Read every mapping of a strict YAML document stream file.

        Returns:
            The validated documents in their original order, or the parser's
            failure prefixed by ``path``.

        """
        if not path.is_file():
            return r[Sequence[flext_cli.t.JsonMapping]].fail(
                flext_cli.c.Cli.YAML_ERR_NOT_FOUND_FMT.format(path=path)
            )
        return FlextCliUtilitiesYaml.yaml_parse_documents(
            path.read_text(encoding=flext_cli.c.DEFAULT_ENCODING)
        ).map_error(lambda error: f"{path}: {error}")

    @staticmethod
    def yaml_parse(text: str) -> p.Result[flext_cli.t.JsonMapping]:
        """Parse one YAML mapping, rejecting duplicate keys.

        A plain read keeps no comments, so it uses the strict one-way loader,
        never the comment-preserving round-trip engine.

        Returns:
            The validated mapping, or the original parsing failure.

        """
        loaded = u.Yaml.unique_key_load_all(text)
        if loaded.failure:
            return r[flext_cli.t.JsonMapping].from_failure(loaded)
        if len(loaded.value) > 1:
            return r[flext_cli.t.JsonMapping].fail(
                f"YAML parse error: expected one document, got {len(loaded.value)}"
            )
        document = loaded.value[0] if loaded.value else None
        if document is None:
            return r[flext_cli.t.JsonMapping].fail(
                "YAML document is empty (no content)"
            )
        if not isinstance(document, Mapping):
            return r[flext_cli.t.JsonMapping].fail(
                "YAML text: YAML document must be a mapping"
            )
        return r[flext_cli.t.JsonMapping].ok(
            FlextCliUtilitiesConversion.YAML_DICT_ADAPTER.validate_python(document)
        )

    @staticmethod
    def yaml_parse_documents(text: str) -> p.Result[Sequence[flext_cli.t.JsonMapping]]:
        """Read every mapping in a strict YAML document stream.

        Returns:
            The validated documents in their original order.

        """
        loaded = u.Yaml.unique_key_load_all(text)
        if loaded.failure:
            return r[Sequence[flext_cli.t.JsonMapping]].from_failure(loaded)
        try:
            documents = tuple(
                FlextCliUtilitiesConversion.YAML_DICT_ADAPTER.validate_python(value)
                for value in loaded.value
            )
        except flext_cli.c.ValidationError as exc:
            return r[Sequence[flext_cli.t.JsonMapping]].fail(
                flext_cli.c.Cli.YAML_ERR_VALIDATION_FMT.format(error=exc), exception=exc
            )
        return r[Sequence[flext_cli.t.JsonMapping]].ok(documents)

    @staticmethod
    def yaml_load_mapping(path: Path) -> flext_cli.t.JsonMapping:
        """Read a required mapping without replacing failures with empty data.

        Returns:
            The validated mapping.

        """
        return FlextCliUtilitiesYaml.yaml_safe_load(path).unwrap()

    @staticmethod
    def yaml_dump(
        path: Path,
        data: flext_cli.t.JsonMapping | flext_cli.t.JsonValue | flext_cli.t.JsonPayload,
        *,
        sort_keys: bool = False,
        indent: int = 2,
    ) -> p.Result[bool]:
        """Serialize YAML and write it to its declared destination.

        Returns:
            Success after the complete write.

        """
        serialized = FlextCliUtilitiesYaml.yaml_dump_str(
            data, sort_keys=sort_keys, indent=indent
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(serialized, encoding=flext_cli.c.DEFAULT_ENCODING)
        return r[bool].ok(value=True)

    @staticmethod
    def yaml_dump_str(
        data: flext_cli.t.Cli.JsonWriteData,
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
            _utilities.FlextCliUtilitiesJson.normalize_json_value(data),
            default_flow_style=False,
            sort_keys=sort_keys,
            allow_unicode=allow_unicode,
            indent=indent,
        )


__all__: list[str] = ["FlextCliUtilitiesYaml"]
