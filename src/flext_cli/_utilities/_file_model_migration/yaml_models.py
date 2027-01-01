"""Published YAML model signatures during their marked migration window.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import functools
import warnings
from pathlib import Path
from typing import TYPE_CHECKING

from flext_core import u

from flext_cli import c, r

if TYPE_CHECKING:
    from collections.abc import Sequence

    from flext_cli import p, t


class FlextCliUtilitiesFileModelMigrationYamlModels:
    """Keep the marked YAML model operations available during migration."""

    @staticmethod
    def files_read_yaml_model[M: t.Cli.ModelLike](
        file_path: t.Cli.TextPath,
        model_type: t.ModelClass[M],
    ) -> p.Result[M]:
        """Read YAML into one model during the one-week migration window.

        Returns:
            The resulting ``p.Result[M]``.

        """
        warnings.warn(
            "compat: u.Cli.files_read_yaml_model -> u.Yaml.yaml_safe_load; "
            "fix: u.Yaml.yaml_safe_load(Path(file_path))"
            ".map(model_type.model_validate)",
            DeprecationWarning,
            stacklevel=3,
        )
        return u.Yaml.yaml_safe_load(Path(file_path)).map(model_type.model_validate)

    @staticmethod
    def files_read_yaml_model_chain[M: t.Cli.ModelLike](
        file_paths: Sequence[t.Cli.TextPath],
        model_type: t.ModelClass[M],
    ) -> p.Result[M]:
        """Merge YAML sources into one model during the one-week migration window.

        Returns:
            The resulting ``p.Result[M]``.

        """
        warnings.warn(
            "compat: u.Cli.files_read_yaml_model_chain -> u.Yaml.yaml_safe_load + "
            "u.config_merge; fix: fail on an empty list, load each source with "
            "u.Yaml.yaml_safe_load, fold the values with u.config_merge, then "
            ".map(model_type.model_validate) once",
            DeprecationWarning,
            stacklevel=3,
        )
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


__all__: list[str] = ["FlextCliUtilitiesFileModelMigrationYamlModels"]
