"""Generic filesystem helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import csv
import shutil
from pathlib import Path
from typing import TYPE_CHECKING

from flext_core import r, u

import flext_cli
from flext_cli import _utilities, t
from flext_cli._utilities import _files

if TYPE_CHECKING:
    from collections.abc import Sequence

    from flext_cli import p


class FlextCliUtilitiesFilesPart01:
    """Implementation part for FlextCliUtilitiesFilesPart01."""

    @staticmethod
    def files_delete(file_path: t.Cli.TextPath) -> p.Result[bool]:
        """Delete one file-system path using canonical error handling.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        path = Path(file_path)

        def _delete() -> None:
            if not path.exists() and not path.is_symlink():
                return
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink()

        return _files.FlextCliUtilitiesFilesPart02.files_execute_bool(
            _delete,
            flext_cli.c.Cli.ERR_FILE_DELETION_FAILED,
        )

    @staticmethod
    def files_read_text(file_path: t.Cli.TextPath) -> p.Result[str]:
        """Read one UTF-8 text file.

        Returns:
            The resulting ``p.Result[str]``.

        """
        return _files.FlextCliUtilitiesFilesPart02.files_execute(
            lambda: Path(file_path).read_text(encoding=flext_cli.c.DEFAULT_ENCODING),
            flext_cli.c.Cli.ERR_TEXT_READ_FAILED,
        )

    @staticmethod
    def files_write_text(file_path: t.Cli.TextPath, content: str) -> p.Result[bool]:
        """Write one UTF-8 text file.

        Returns:
            The resulting ``p.Result[bool]``.

        """

        def _write() -> bool:
            Path(file_path).write_text(content, encoding=flext_cli.c.DEFAULT_ENCODING)
            return True

        return _files.FlextCliUtilitiesFilesPart02.files_execute(
            _write,
            flext_cli.c.Cli.ERR_TEXT_WRITE_FAILED,
        )

    @staticmethod
    def files_read_json(file_path: t.Cli.TextPath) -> p.Result[t.JsonValue]:
        """Read one JSON file and validate to canonical JSON value.

        Returns:
            The resulting ``p.Result[t.JsonValue]``.

        """

        def _load() -> t.JsonValue:
            raw = Path(file_path).read_text(encoding=flext_cli.c.DEFAULT_ENCODING)
            return (
                _utilities.FlextCliUtilitiesConversion
            ).JSON_VALUE_ADAPTER.validate_json(raw)

        return _files.FlextCliUtilitiesFilesPart02.files_execute(
            _load,
            flext_cli.c.Cli.ERR_JSON_LOAD_FAILED,
        )

    @staticmethod
    def files_read_json_model[M: t.Cli.ModelLike](
        file_path: t.Cli.TextPath,
        model_type: t.ModelClass[M],
    ) -> p.Result[M]:
        """Read one JSON file directly into one Pydantic model.

        Returns:
            The resulting ``p.Result[M]``.

        """
        # NOTE (multi-agent): Model classes use the canonical t.ModelClass alias.

        def _load() -> M:
            raw = Path(file_path).read_bytes()
            loaded: M = model_type.model_validate_json(raw)
            return loaded

        return _files.FlextCliUtilitiesFilesPart02.files_execute(
            _load,
            flext_cli.c.Cli.ERR_JSON_LOAD_FAILED,
        )

    @staticmethod
    def files_read_yaml(file_path: t.Cli.TextPath) -> p.Result[t.JsonValue]:
        """Read one YAML file and validate to canonical JSON value.

        Returns:
            The resulting ``p.Result[t.JsonValue]``.

        """
        return u.Yaml.yaml_safe_load(Path(file_path)).map(
            _utilities.FlextCliUtilitiesConversion.JSON_VALUE_ADAPTER.validate_python,
        )

    @staticmethod
    def files_read_yaml_model[M: t.Cli.ModelLike](
        file_path: t.Cli.TextPath,
        model_type: t.ModelClass[M],
    ) -> p.Result[M]:
        """Read YAML directly into one caller-supplied validated model.

        Returns:
            The resulting ``p.Result[M]``.

        """
        return u.Yaml.yaml_safe_load(Path(file_path)).map(model_type.model_validate)

    @staticmethod
    def files_read_yaml_model_chain[M: t.Cli.ModelLike](
        file_paths: Sequence[t.Cli.TextPath],
        model_type: t.ModelClass[M],
    ) -> p.Result[M]:
        """Merge ordered YAML sources and validate the final payload once.

        Returns:
            The resulting ``p.Result[M]``.

        """
        sources = tuple(Path(file_path) for file_path in file_paths)
        if not sources:
            return r[M].fail(flext_cli.c.Cli.ERR_FILE_PATH_EMPTY)
        first = u.Yaml.yaml_safe_load(sources[0])
        if first.failure:
            return first.map(model_type.model_validate)
        merged: t.JsonMapping = first.value
        for source in sources[1:]:
            loaded = u.Yaml.yaml_safe_load(source)
            if loaded.failure:
                return loaded.map(model_type.model_validate)
            merged = u.config_merge(merged, loaded.value)
        return r[t.JsonMapping].ok(merged).map(model_type.model_validate)

    @staticmethod
    def files_write_csv(
        file_path: t.Cli.TextPath,
        rows: Sequence[Sequence[str]],
    ) -> p.Result[bool]:
        """Write one CSV file from row sequence.

        Returns:
            The resulting ``p.Result[bool]``.

        """

        def _write() -> bool:
            with Path(file_path).open(
                mode="w",
                encoding=flext_cli.c.DEFAULT_ENCODING,
                newline="",
            ) as handle:
                writer = csv.writer(handle)
                for row in rows:
                    writer.writerow(list(row))
            return True

        return _files.FlextCliUtilitiesFilesPart02.files_execute(
            _write,
            flext_cli.c.Cli.ERR_CSV_WRITE_FAILED,
        )


__all__: list[str] = ["FlextCliUtilitiesFilesPart01"]
