"""Test-oriented file helpers generalized for reuse through ``u.Cli``.

These operations are generic enough to be used by tests, examples, and
maintenance scripts, but were originally duplicated in ``flext-tests``.
They live here so ``flext-tests`` can delegate to ``u.Cli`` instead of
reimplementing them.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

from flext_core import u

import flext_cli
from flext_cli import _utilities, t
from flext_cli._models import FlextCliModelsFiles

if TYPE_CHECKING:
    from flext_cli import p


if TYPE_CHECKING:
    from pathlib import Path


class FlextCliUtilitiesFileTestHelpers:
    """Own the shared file assertions and content parsing without wrapper parts."""

    @staticmethod
    def files_assert_exists(
        path: Path,
        *,
        options: FlextCliModelsFiles.FileAssertionOptions | None = None,
    ) -> Path:
        """Assert the requested file-system properties.

        Returns:
            The validated path.

        Raises:
            AssertionError: If any selected predicate fails.

        """
        predicates = (
            options
            if options is not None
            else FlextCliModelsFiles.FileAssertionOptions()
        )
        FlextCliUtilitiesFileTestHelpers._assert_path_kind(path, predicates)
        if predicates.not_empty is True:
            if path.is_file() and path.stat().st_size == 0:
                msg = f"Expected non-empty file: {path}"
                raise AssertionError(msg)
            if path.is_dir() and not any(path.iterdir()):
                msg = f"Expected non-empty directory: {path}"
                raise AssertionError(msg)
        if predicates.readable is True and not os.access(path, os.R_OK):
            msg = f"Expected readable path: {path}"
            raise AssertionError(msg)
        if predicates.writable is True and not os.access(path, os.W_OK):
            msg = f"Expected writable path: {path}"
            raise AssertionError(msg)
        return path

    @staticmethod
    def _assert_path_kind(
        path: Path,
        predicates: FlextCliModelsFiles.FileAssertionOptions,
    ) -> None:
        for required, matches, kind in (
            (predicates.is_file, path.is_file, "file"),
            (predicates.is_dir, path.is_dir, "directory"),
        ):
            if required is not None and matches() != required:
                expected = kind if required else f"non-{kind}"
                msg = f"Expected {expected}: {path}"
                raise AssertionError(msg)

    @staticmethod
    def files_parse_content(path: Path, fmt: str) -> p.Result[t.JsonMapping]:
        """Parse JSON, YAML or TOML through the existing format owner.

        Returns:
            The parsed mapping or the format owner's original failure.

        """
        if fmt == flext_cli.c.Cli.FILE_FORMAT_JSON:
            result = _utilities.FlextCliUtilitiesJson.json_read(path)
        elif fmt == flext_cli.c.Cli.FILE_FORMAT_YAML:
            result = u.Yaml.yaml_safe_load(path)
        elif fmt == flext_cli.c.Cli.FILE_FORMAT_TOML:
            result = _utilities.FlextCliUtilitiesToml.toml_read_json(path)
        else:
            msg = f"Cannot parse format: {fmt}"
            return flext_cli.r[t.JsonMapping].fail(msg)
        return result


__all__: list[str] = ["FlextCliUtilitiesFileTestHelpers"]
