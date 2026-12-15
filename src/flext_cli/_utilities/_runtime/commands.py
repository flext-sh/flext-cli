"""Public process-execution surface of ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import shlex
from pathlib import Path
from typing import TYPE_CHECKING

import flext_cli
from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessExecution

if TYPE_CHECKING:
    from collections.abc import Sequence


if TYPE_CHECKING:
    from collections.abc import Mapping


class FlextCliUtilitiesRuntimeCommands(
    FlextCliUtilitiesRuntimeProcessExecution,
):
    """Execute commands through a single typed request."""

    if TYPE_CHECKING:

        @staticmethod
        def _resolved_env(
            env: Mapping[str, str] | None,
            remove_env_keys: Sequence[str] = (),
            *,
            inherit_environment: bool = True,
        ) -> dict[str, str] | None: ...

    @classmethod
    def run(
        cls,
        cmd: Sequence[str],
        request: flext_cli.p.Cli.RunRequest | None = None,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.CommandOutput]:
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
            flext_cli.m.Cli.RunRequest()
            if request is None
            else flext_cli.m.Cli.RunRequest.model_validate(
                request, from_attributes=True
            )
        )
        mode = request.output
        to_file = mode == flext_cli.c.Cli.ProcessOutputMode.FILE
        # The command is materialized only after the engine ran, inside its
        # pre-spawn signal capture; an iterable is never read before it.

        def shape(
            output: flext_cli.p.Cli.CommandBytesOutput,
        ) -> flext_cli.p.Result[flext_cli.p.Cli.CommandOutput]:
            fields = {"outcome": output.outcome, "duration": output.duration}
            if mode == flext_cli.c.Cli.ProcessOutputMode.BYTES:
                return flext_cli.r[flext_cli.p.Cli.CommandOutput].ok(
                    flext_cli.m.Cli.CommandOutput.model_validate({
                        **fields,
                        "stdout_bytes": output.stdout,
                        "stderr_bytes": output.stderr,
                    }),
                )
            try:
                stdout = output.stdout.decode("utf-8")
                stderr = output.stderr.decode("utf-8")
            except UnicodeDecodeError as exc:
                return flext_cli.r[flext_cli.p.Cli.CommandOutput].fail(
                    f"non-UTF-8 output from {shlex.join(list(cmd))}: {exc}",
                    exception=exc,
                )
            return flext_cli.r[flext_cli.p.Cli.CommandOutput].ok(
                flext_cli.m.Cli.CommandOutput.model_validate({
                    **fields,
                    "stdout": stdout,
                    "stderr": stderr,
                }),
            )

        def require_success(
            output: flext_cli.p.Cli.CommandOutput,
        ) -> flext_cli.p.Result[flext_cli.p.Cli.CommandOutput]:
            if not request.check or cls.process_succeeded(output.outcome):
                return flext_cli.r[flext_cli.p.Cli.CommandOutput].ok(output)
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
            return flext_cli.r[flext_cli.p.Cli.CommandOutput].fail(
                f"failed ({output.outcome.raw_return_code}): "
                f"{shlex.join(list(cmd))}: "
                f"timed_out={output.outcome.timed_out}, "
                f"elapsed={output.duration:.3f}s, "
                f"forwarded_signal={output.outcome.forwarded_signal}: {detail}",
                error_code=(
                    flext_cli.c.Cli.ERROR_CODE_PROCESS_EXIT
                    if output.outcome.raw_return_code
                    != flext_cli.c.Cli.EXIT_CODE_SUCCESS
                    and not output.outcome.timed_out
                    else None
                ),
                error_data={
                    flext_cli.c.Cli.PROCESS_EXIT_CODE_KEY: (
                        output.outcome
                    ).raw_return_code,
                    flext_cli.c.Cli.PROCESS_TIMED_OUT_KEY: output.outcome.timed_out,
                    flext_cli.c.Cli.PROCESS_FORWARDED_SIGNAL_KEY: (
                        output.outcome.forwarded_signal
                    ),
                },
            )

        return (
            cls
            ._execute_streamed_process(
                flext_cli.m.Cli.RuntimeProcessRequest.model_validate({
                    "cmd": cmd,
                    "cwd": request.cwd,
                    "env": cls._resolved_env(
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
                        flext_cli.settings.cli_process_heartbeat_seconds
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
                        flext_cli.c.Cli.ProcessOutputMode.TEXT,
                        flext_cli.c.Cli.ProcessOutputMode.BYTES,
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
