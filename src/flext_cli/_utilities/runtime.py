"""Extracted facade class for runtime.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
from collections.abc import Mapping, Sequence
from typing import BinaryIO, ClassVar, override

from flext_core import u

from flext_cli import c, m, p, r
from flext_cli._utilities import (
    TimeoutExpired,
    spawn_streamed_process,
    streamed_creation_flags,
)
from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeCommands


class FlextCliUtilitiesRuntime(FlextCliUtilitiesRuntimeCommands):
    """Connect typed process components to the native subprocess owner."""

    _module_logger: ClassVar[p.Logger] = u.fetch_logger(__name__)

    @staticmethod
    def process_env(
        *,
        overrides: Mapping[str, str] | None = None,
        remove_keys: Sequence[str] = (),
    ) -> dict[str, str]:
        """Resolve inherited process inputs through the environment model.

        Returns:
            The resulting ``dict[str, str]``.

        """
        return m.Cli.ProcessEnvironmentSpec.model_validate({
            "base_env": dict(os.environ),
            "overrides": overrides if overrides is not None else {},
            "remove_keys": tuple(remove_keys),
        }).resolve()

    @staticmethod
    @override
    def _resolved_env(
        env: Mapping[str, str] | None,
        remove_env_keys: Sequence[str] = (),
        *,
        inherit_environment: bool = True,
    ) -> dict[str, str] | None:
        """Apply overlays and explicit removals without borrowing environments.

        Returns:
            The resulting ``dict[str, str] | None``.

        """
        if not inherit_environment:
            return {
                key: value
                for key, value in (() if env is None else env.items())
                if key not in remove_env_keys
            }
        if env is None and not remove_env_keys:
            return None
        return FlextCliUtilitiesRuntime.process_env(
            overrides=env, remove_keys=remove_env_keys
        )

    @staticmethod
    @override
    def _spawn_streamed_process(
        command: p.Cli.RuntimeSpawnCommand,
        stdin_handle: BinaryIO | None,
        *,
        options: p.Cli.RuntimeSpawnOptions,
    ) -> p.Cli.ProcessHandle:
        """Delegate child creation to the single native process engine.

        Returns:
            The resulting ``p.Cli.ProcessHandle``.

        """
        return spawn_streamed_process(
            command.cmd,
            command.cwd,
            command.env,
            stdin_handle,
            options=options,
        )

    @staticmethod
    def child_communicate(
        process: p.Cli.ProcessHandle,
        *,
        timeout: float | None,
    ) -> p.Result[tuple[bytes, bytes]]:
        """Drain process pipes through the declared timeout result boundary.

        Returns:
            The resulting ``p.Result[tuple[bytes, bytes]]``.

        """
        try:
            stdout, stderr = process.communicate(timeout=timeout)
        except TimeoutExpired as exc:
            return r[tuple[bytes, bytes]].fail(
                f"timeout {exc.timeout}s: pid {process.pid}",
            )
        except c.EXC_OS_VALUE as exc:
            return r[tuple[bytes, bytes]].fail(
                f"process wait error: {exc}", exception=exc
            )
        return r[tuple[bytes, bytes]].ok((stdout or b"", stderr or b""))

    @staticmethod
    @override
    def _streamed_creation_flags() -> int:
        """Read native platform containment flags.

        Returns:
            The resulting ``int``.

        """
        return streamed_creation_flags()


__all__: list[str] = ["FlextCliUtilitiesRuntime"]
