"""Start of managed child processes through the runtime owner.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import shlex
from typing import TYPE_CHECKING

from flext_cli import c, m, p, r
from flext_cli._utilities import FlextCliUtilitiesRuntime
from flext_cli._utilities._processes import FlextCliUtilitiesProcessesManaged

if TYPE_CHECKING:
    from collections.abc import Sequence

    from flext_cli import t


class FlextCliUtilitiesProcessesStart:
    """Start children that callers drive through ``p.Cli.ManagedProcess``."""

    @staticmethod
    def process_start(
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
        capture: bool = True,
        start_new_session: bool = False,
    ) -> p.Result[p.Cli.ManagedProcess]:
        """Start a managed child with captured or inherited standard streams.

        Capture preserves interactive pipes by default. Disabling it inherits
        stdin, stdout, and stderr without accumulating output in the handle.
        A new POSIX session gives the returned handle ownership of the child's
        process group: ``terminate`` and ``kill`` signal every descendant,
        including ones that outlive the leader; the caller stays responsible
        for reaping. The single audited runtime engine spawns every child.

        Returns:
            The existing managed child through its public ``p.Cli`` contract.

        """
        launch = options if options is not None else m.Cli.ProcessOptions()
        forwarded_fds = tuple(launch.pass_fds)
        if any(
            isinstance(file_descriptor, bool) or file_descriptor < 0
            for file_descriptor in forwarded_fds
        ):
            return r[p.Cli.ManagedProcess].fail(
                "process pass_fds must contain non-negative file descriptors",
            )
        if os.name == "nt" and forwarded_fds:
            return r[p.Cli.ManagedProcess].fail(
                "process pass_fds is unsupported on Windows",
            )
        resolved_env = FlextCliUtilitiesRuntime.resolved_process_env(
            launch.env,
            launch.remove_env_keys,
            inherit_environment=launch.inherit_environment,
        )
        try:
            process = FlextCliUtilitiesRuntime.spawn_runtime_process(
                m.Cli.RuntimeSpawnCommand(cmd=tuple(cmd), cwd=cwd, env=resolved_env),
                None,
                options=m.Cli.RuntimeSpawnOptions(
                    capture_output=capture,
                    combine_output=False,
                    stdin_mode="pipe" if capture else "inherit",
                    start_new_session=start_new_session,
                    pass_fds=forwarded_fds,
                ),
            )
        except c.EXC_OS_VALUE as exc:
            return r[p.Cli.ManagedProcess].fail(
                f"execution error: {shlex.join(list(cmd))}: {exc}",
                exception=exc,
            )
        return r[p.Cli.ManagedProcess].ok(
            FlextCliUtilitiesProcessesManaged(
                process,
                cwd=cwd,
                env=resolved_env,
                session_leader=start_new_session,
            ),
        )


__all__: list[str] = ["FlextCliUtilitiesProcessesStart"]
