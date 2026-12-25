"""Names of ``u.Cli`` in their one-week migration window.

Each one warns with its replacement. The module leaves as a whole when the
window closes.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import functools
from pathlib import Path
from typing import TYPE_CHECKING
from warnings import deprecated

from flext_core import u

from flext_cli import c, r, t
from flext_cli._utilities import FlextCliUtilitiesRuntime

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from flext_cli import p


class FlextCliUtilitiesDeprecations:
    """Keep each retired name working until its last reader moves."""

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

    @deprecated(
        "compat: u.Cli.SignalWave -> u.Cli.process_signal_wave; "
        "fix: with u.Cli.process_signal_wave() as wave, and annotate it with "
        "p.Cli.SignalWave",
    )
    class SignalWave:
        """Signal wave during the one-week migration window."""

        def __new__(cls) -> p.Cli.SignalWave:
            """Build the wave of the runtime part.

            Returns:
                The new signal wave.

            """
            return FlextCliUtilitiesRuntime.signal_wave()

    @deprecated(
        "compat: u.Cli.ManagedProcess -> u.Cli.process_start; "
        "fix: u.Cli.process_start(cmd, cwd, options=...), and annotate its value "
        "with p.Cli.ManagedProcess",
    )
    class ManagedProcess:
        """Managed process handle during the one-week migration window."""

        def __new__(
            cls,
            process: p.Cli.ProcessHandle,
            *,
            cwd: t.Cli.TextPath | None,
            env: Mapping[str, str] | None,
            session_leader: bool = False,
        ) -> p.Cli.ManagedProcess:
            """Build the handle of the runtime part.

            Returns:
                The handle that drives ``process``.

            """
            return FlextCliUtilitiesRuntime.process_handle(
                process, cwd=cwd, env=env, session_leader=session_leader
            )


__all__: list[str] = ["FlextCliUtilitiesDeprecations"]
