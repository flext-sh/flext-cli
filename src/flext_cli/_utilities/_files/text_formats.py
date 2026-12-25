"""Generic filesystem helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import csv
import functools
import shutil
from pathlib import Path
from typing import TYPE_CHECKING
from warnings import deprecated

from flext_core import u

from flext_cli import c, r, t
from flext_cli._utilities import FlextCliUtilitiesConversion
from flext_cli._utilities._files import FlextCliUtilitiesFilesWrites

if TYPE_CHECKING:
    from collections.abc import Sequence

    from flext_cli import p


class FlextCliUtilitiesFilesTextFormats:
    """Text format reads and writes."""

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

        return FlextCliUtilitiesFilesWrites.files_execute_bool(
            _delete,
            c.Cli.ERR_FILE_DELETION_FAILED,
        )

    @staticmethod
    def files_read_text(file_path: t.Cli.TextPath) -> p.Result[str]:
        """Read one UTF-8 text file.

        Returns:
            The resulting ``p.Result[str]``.

        """
        return FlextCliUtilitiesFilesWrites.files_execute(
            lambda: Path(file_path).read_text(encoding=c.DEFAULT_ENCODING),
            c.Cli.ERR_TEXT_READ_FAILED,
        )

    @staticmethod
    def files_write_text(file_path: t.Cli.TextPath, content: str) -> p.Result[bool]:
        """Write one UTF-8 text file.

        Returns:
            The resulting ``p.Result[bool]``.

        """

        def _write() -> bool:
            Path(file_path).write_text(content, encoding=c.DEFAULT_ENCODING)
            return True

        return FlextCliUtilitiesFilesWrites.files_execute(
            _write,
            c.Cli.ERR_TEXT_WRITE_FAILED,
        )

    @staticmethod
    def files_read_json(file_path: t.Cli.TextPath) -> p.Result[t.JsonValue]:
        """Read one JSON file and validate to canonical JSON value.

        Returns:
            The resulting ``p.Result[t.JsonValue]``.

        """

        def _load() -> t.JsonValue:
            raw = Path(file_path).read_text(encoding=c.DEFAULT_ENCODING)
            return (FlextCliUtilitiesConversion).JSON_VALUE_ADAPTER.validate_json(raw)

        return FlextCliUtilitiesFilesWrites.files_execute(
            _load,
            c.Cli.ERR_JSON_LOAD_FAILED,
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

        return FlextCliUtilitiesFilesWrites.files_execute(
            _load,
            c.Cli.ERR_JSON_LOAD_FAILED,
        )

    @staticmethod
    def files_read_yaml(file_path: t.Cli.TextPath) -> p.Result[t.JsonValue]:
        """Read one YAML file and validate to canonical JSON value.

        Returns:
            The resulting ``p.Result[t.JsonValue]``.

        """
        return u.Yaml.yaml_safe_load(Path(file_path)).map(
            FlextCliUtilitiesConversion.JSON_VALUE_ADAPTER.validate_python,
        )

    @staticmethod
    @deprecated(
        "compat: u.Cli.files_read_yaml_model -> u.Yaml.yaml_safe_load; "
        "fix: u.Yaml.yaml_safe_load(Path(file_path)).map(model_type.model_validate)",
    )
    def files_read_yaml_model[M: t.Cli.ModelLike](
        file_path: t.Cli.TextPath,
        model_type: t.ModelClass[M],
    ) -> p.Result[M]:
        """Read YAML into one model during the one-week migration window.

        Returns:
            The resulting ``p.Result[M]``.

        """
        return u.Yaml.yaml_safe_load(Path(file_path)).map(model_type.model_validate)

    @staticmethod
    @deprecated(
        "compat: u.Cli.files_read_yaml_model_chain -> u.Yaml.yaml_safe_load + "
        "u.config_merge; fix: fail on an empty list, load each source with "
        "u.Yaml.yaml_safe_load, fold the values with u.config_merge, then "
        ".map(model_type.model_validate) once",
    )
    def files_read_yaml_model_chain[M: t.Cli.ModelLike](
        file_paths: Sequence[t.Cli.TextPath],
        model_type: t.ModelClass[M],
    ) -> p.Result[M]:
        """Merge YAML sources into one model during the one-week migration window.

        Returns:
            The resulting ``p.Result[M]``.

        """
        sources = tuple(Path(file_path) for file_path in file_paths)
        if not sources:
            return r[M].fail(c.Cli.ERR_FILE_PATH_EMPTY)
        merged = u.Yaml.yaml_safe_load(sources[0])
        for source in sources[1:]:
            if merged.failure:
                break
            base = merged.value
            merged = u.Yaml.yaml_safe_load(source).map(
                functools.partial(u.config_merge, base),
            )
        return merged.map(model_type.model_validate)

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
                encoding=c.DEFAULT_ENCODING,
                newline="",
            ) as handle:
                writer = csv.writer(handle)
                for row in rows:
                    writer.writerow(list(row))
            return True

        return FlextCliUtilitiesFilesWrites.files_execute(
            _write,
            c.Cli.ERR_CSV_WRITE_FAILED,
        )


__all__: list[str] = ["FlextCliUtilitiesFilesTextFormats"]
