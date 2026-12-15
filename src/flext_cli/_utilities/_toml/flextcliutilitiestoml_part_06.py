"""Generic TOML helpers shared through ``u.Cli.toml_*``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import tomlkit
from flext_core import u
from tomlkit.exceptions import KeyAlreadyPresent, ParseError
from tomlkit.toml_document import TOMLDocument

import flext_cli
from flext_cli import _utilities
from flext_cli._utilities import _toml

if TYPE_CHECKING:
    from flext_cli import p


if TYPE_CHECKING:
    from pathlib import Path


class FlextCliUtilitiesTomlPart06:
    """Implementation part for FlextCliUtilitiesTomlPart06."""

    @staticmethod
    def toml_read(path: Path) -> TOMLDocument | None:
        """Read a TOML document, returning ``None`` only when the file is missing.

        A path for which ``Path.exists()`` is false returns ``None``. Read and
        parse exceptions propagate unchanged.

        Returns:
            The parsed ``TOMLDocument``, or ``None`` when the path does not exist.

        """
        if not path.exists():
            return None
        return tomlkit.parse(path.read_text(encoding=flext_cli.c.DEFAULT_ENCODING))

    @staticmethod
    def toml_read_document(
        path: Path, *, source: str | None = None
    ) -> p.Result[TOMLDocument]:
        """Read a TOML document at the typed ``r`` boundary.

        ``source`` retains an already captured source without reading it again.
        Otherwise ``toml_read`` owns reading and parsing. This boundary carries its
        outcomes as typed failures that retain the native exception: a missing
        file fails as not found, an ``OSError`` as a failed read operation, and
        a ``tomlkit`` ``ParseError`` or ``KeyAlreadyPresent`` as a validation
        failure. Any other exception propagates unchanged.

        Returns:
            The parsed document, or the typed failure carrying the native cause.

        """
        try:
            doc = (
                FlextCliUtilitiesTomlPart06.toml_read(path)
                if source is None
                else tomlkit.parse(source)
            )
        except OSError as exc:
            return flext_cli.e.fail_operation(
                "read TOML", exc, result_type=flext_cli.r[TOMLDocument]
            )
        except (ParseError, KeyAlreadyPresent) as exc:
            return flext_cli.e.fail_validation(
                f"TOML parse failed for: {path}",
                error=exc,
                result_type=flext_cli.r[TOMLDocument],
            )
        if doc is None:
            return flext_cli.e.fail_not_found(
                "TOML file", str(path), result_type=flext_cli.r[TOMLDocument]
            )
        return flext_cli.r[TOMLDocument].ok(doc)

    @staticmethod
    def toml_read_json(path: Path) -> p.Result[flext_cli.t.JsonMapping]:
        """Read TOML and return the unwrapped root table as ``JsonMapping``.

        Returns:
            The resulting ``p.Result[t.JsonMapping]``.

        """
        if not path.exists():
            return flext_cli.e.fail_not_found(
                "TOML file",
                str(path),
                result_type=flext_cli.r[flext_cli.t.JsonMapping],
            )
        try:
            original_rendered = path.read_text(encoding=flext_cli.c.DEFAULT_ENCODING)
        except OSError as exc:
            return flext_cli.e.fail_operation(
                "read TOML", exc, result_type=flext_cli.r[flext_cli.t.JsonMapping]
            )
        mapping = (_toml.FlextCliUtilitiesTomlPart01).toml_mapping_from_text(
            original_rendered
        )
        if mapping is None:
            return flext_cli.e.fail_validation(
                f"TOML parse failed for: {path}",
                result_type=flext_cli.r[flext_cli.t.JsonMapping],
            )
        return flext_cli.r[flext_cli.t.JsonMapping].ok(mapping)

    @staticmethod
    def _resolve_taplo_config(path: Path) -> Path | None:
        """Resolve the nearest ``.taplo.toml`` for a pyproject file.

        Returns:
            The resulting ``Path | None``.

        """
        resolved = path.resolve()
        for candidate in (resolved.parent, *resolved.parents):
            config_path = candidate / ".taplo.toml"
            if config_path.is_file():
                return config_path
        return None

    @staticmethod
    def _format_pyproject(path: Path) -> p.Result[bool]:
        """Format managed ``pyproject.toml`` files with taplo when available.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        if path.name != flext_cli.c.PYPROJECT_FILENAME:
            return flext_cli.r[bool].ok(value=False)
        command = ["taplo", "format"]
        config_path = FlextCliUtilitiesTomlPart06._resolve_taplo_config(path)
        if config_path is not None:
            command.extend(["--config", str(config_path)])
        command.append(str(path))
        return (
            _utilities.FlextCliUtilitiesRuntime
            .run(command, flext_cli.m.Cli.RunRequest(cwd=path.parent, check=False))
            .map_error(lambda err: err or f"taplo format failed: {path}")
            .flat_map(
                lambda output: (
                    flext_cli.r[bool].ok(value=True)
                    if (_utilities.FlextCliUtilitiesRuntime).process_succeeded(
                        output.outcome
                    )
                    else flext_cli.r[bool].fail(
                        (output.stderr or output.stdout).strip()
                        or f"taplo format failed: {path}",
                    )
                ),
            )
        )

    @staticmethod
    def toml_write_document(path: Path, doc: TOMLDocument) -> p.Result[bool]:
        """Write a TOML document and format managed pyproject files.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            u.write_file(path, doc.as_string(), encoding=flext_cli.c.DEFAULT_ENCODING)
        except OSError as exc:
            return flext_cli.e.fail_operation(
                "TOML write", exc, result_type=flext_cli.r[bool]
            )
        return (
            FlextCliUtilitiesTomlPart06
            ._format_pyproject(path)
            .map_error(lambda err: err or f"taplo format failed: {path}")
            .map(lambda _ok: True)
        )


__all__: list[str] = ["FlextCliUtilitiesTomlPart06"]
