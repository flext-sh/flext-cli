"""Process facade of ``u.Cli``: finished runs and managed children.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from warnings import deprecated

from flext_cli._utilities._runtime import (
    FlextCliUtilitiesRuntimeCommands,
    FlextCliUtilitiesRuntimeManagedStart,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from flext_cli import p, t


class FlextCliUtilitiesRuntime(
    FlextCliUtilitiesRuntimeCommands,
    FlextCliUtilitiesRuntimeManagedStart,
):
    """Connect typed process components to the native subprocess owner."""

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


__all__: list[str] = ["FlextCliUtilitiesRuntime"]
