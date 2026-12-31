"""Public process-execution surface of ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import shlex
from pathlib import Path
from typing import TYPE_CHECKING, override

from flext_cli import c, m, p, r, settings
from flext_cli._utilities import FlextCliUtilitiesNativeRuntime, TimeoutExpired
from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessExecution

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from typing import BinaryIO


class FlextCliUtilitiesRuntimeCommands(
    FlextCliUtilitiesRuntimeProcessExecution,
):
    """Execute commands through a single typed request."""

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
    def resolved_process_env(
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
        return FlextCliUtilitiesRuntimeCommands.process_env(
            overrides=env, remove_keys=remove_env_keys
        )

    @staticmethod
    @override
    def spawn_runtime_process(
        command: p.Cli.RuntimeSpawnCommand,
        stdin_handle: BinaryIO | None,
        *,
        options: p.Cli.RuntimeSpawnOptions,
    ) -> p.Cli.ProcessHandle:
        """Delegate child creation to the single native process engine.

        Returns:
            The resulting ``p.Cli.ProcessHandle``.

        """
        return FlextCliUtilitiesNativeRuntime.spawn_streamed_process(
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
        return FlextCliUtilitiesNativeRuntime.streamed_creation_flags()

    @classmethod
    def run(
        cls,
        cmd: Sequence[str],
        request: p.Cli.RunRequest | None = None,
    ) -> p.Result[p.Cli.CommandOutput]:
        """Shape one validated request around the unchanged streamed engine.

        The ``output`` mode selects capture, inherited streams or durable
        files; TEXT decodes UTF-8 and BYTES keeps the exact bytes. With
        ``check`` a non-zero, timed-out or interrupted child fails with its
        typed outcome in ``error_data`` (``c.Cli.PROCESS_EXIT_CODE_KEY``,
        ``PROCESS_TIMED_OUT_KEY``, ``PROCESS_FORWARDED_SIGNAL_KEY``); a
        completed non-zero child without a timeout has
        ``c.Cli.ERROR_CODE_PROCESS_EXIT``. Without ``check`` the outcome is
        returned as success. Native lifecycle and decoding failures retain
        their original failure.

        Returns:
            The command payload, or the failure described above.

        """
        request = (
            m.Cli.RunRequest()
            if request is None
            else m.Cli.RunRequest.model_validate(request, from_attributes=True)
        )
        mode = request.output
        to_file = mode == c.Cli.ProcessOutputMode.FILE
        # The command is materialized only after the engine ran, inside its
        # pre-spawn signal capture; an iterable is never read before it.

        def shape(
            output: p.Cli.CommandBytesOutput,
        ) -> p.Result[p.Cli.CommandOutput]:
            fields = {"outcome": output.outcome, "duration": output.duration}
            if mode == c.Cli.ProcessOutputMode.BYTES:
                return r[p.Cli.CommandOutput].ok(
                    m.Cli.CommandOutput.model_validate({
                        **fields,
                        "stdout_bytes": output.stdout,
                        "stderr_bytes": output.stderr,
                    }),
                )
            try:
                stdout = output.stdout.decode("utf-8")
                stderr = output.stderr.decode("utf-8")
            except UnicodeDecodeError as exc:
                return r[p.Cli.CommandOutput].fail(
                    f"non-UTF-8 output from {shlex.join(list(cmd))}: {exc}",
                    exception=exc,
                )
            return r[p.Cli.CommandOutput].ok(
                m.Cli.CommandOutput.model_validate({
                    **fields,
                    "stdout": stdout,
                    "stderr": stderr,
                }),
            )

        def require_success(
            output: p.Cli.CommandOutput,
        ) -> p.Result[p.Cli.CommandOutput]:
            if not request.check or cls.process_succeeded(output.outcome):
                return r[p.Cli.CommandOutput].ok(output)
            detail = "\n".join(
                filter(
                    None,
                    (
                        stream.strip()
                        for stream in (
                            output.stderr
                            or output.stderr_bytes.decode(errors="replace"),
                            output.stdout
                            or output.stdout_bytes.decode(errors="replace"),
                        )
                    ),
                ),
            )
            return r[p.Cli.CommandOutput].fail(
                f"failed ({output.outcome.raw_return_code}): "
                f"{shlex.join(list(cmd))}: "
                f"timed_out={output.outcome.timed_out}, "
                f"elapsed={output.duration:.3f}s, "
                f"forwarded_signal={output.outcome.forwarded_signal}: {detail}",
                error_code=(
                    c.Cli.ERROR_CODE_PROCESS_EXIT
                    if output.outcome.raw_return_code != c.Cli.EXIT_CODE_SUCCESS
                    and not output.outcome.timed_out
                    else None
                ),
                error_data={
                    c.Cli.PROCESS_EXIT_CODE_KEY: (output.outcome).raw_return_code,
                    c.Cli.PROCESS_TIMED_OUT_KEY: output.outcome.timed_out,
                    c.Cli.PROCESS_FORWARDED_SIGNAL_KEY: (
                        output.outcome.forwarded_signal
                    ),
                },
            )

        return (
            cls
            ._execute_streamed_process(
                m.Cli.RuntimeProcessRequest.model_validate({
                    "cmd": cmd,
                    "cwd": request.cwd,
                    "env": cls.resolved_process_env(
                        request.env,
                        request.remove_env_keys,
                        inherit_environment=request.inherit_environment,
                    ),
                    "input_data": request.input_data,
                    "inherit_stdin": request.inherit_stdin,
                    "timeout": request.timeout,
                    "deadline": request.deadline,
                    "live": request.live,
                    "heartbeat_seconds": (
                        settings.cli_process_heartbeat_seconds
                        if to_file
                        and request.live
                        and request.heartbeat_seconds is None
                        else request.heartbeat_seconds
                    ),
                    "isolation": request.isolation,
                    "pass_fds": tuple(request.pass_fds),
                    "signal_wave": request.signal_wave,
                    "capture_output": mode
                    in {
                        c.Cli.ProcessOutputMode.TEXT,
                        c.Cli.ProcessOutputMode.BYTES,
                    },
                    "output_path": (
                        Path(request.output_file)
                        if to_file and request.output_file is not None
                        else None
                    ),
                    "stderr_path": (
                        Path(request.stderr_file)
                        if to_file and request.stderr_file is not None
                        else None
                    ),
                }),
            )
            .flat_map(shape)
            .flat_map(require_success)
        )


__all__: list[str] = ["FlextCliUtilitiesRuntimeCommands"]
