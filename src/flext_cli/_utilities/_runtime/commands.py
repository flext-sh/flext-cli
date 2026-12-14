"""Public process-execution surface of ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import shlex
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING, overload
from warnings import deprecated

import flext_cli
from flext_cli import m, p, t
from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessExecution

if TYPE_CHECKING:
    from collections.abc import Mapping


class FlextCliUtilitiesRuntimeCommands(
    FlextCliUtilitiesRuntimeProcessExecution,
):
    """Expose the single ``run`` method; old names only forward to it."""

    if TYPE_CHECKING:

        @staticmethod
        def _resolved_env(
            env: Mapping[str, str] | None,
            remove_env_keys: Sequence[str] = (),
            *,
            inherit_environment: bool = True,
        ) -> dict[str, str] | None: ...

    @classmethod
    def _compose_run(
        cls,
        cmd: Sequence[str],
        request: m.Cli.RunRequest,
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
        mode = request.output
        to_file = mode == flext_cli.c.Cli.ProcessOutputMode.FILE
        # The command is materialized only after the engine ran, inside its
        # pre-spawn signal capture; an iterable is never read before it.

        def shape(
            output: p.Cli.CommandBytesOutput,
        ) -> p.Result[p.Cli.CommandOutput]:
            fields = {"outcome": output.outcome, "duration": output.duration}
            if mode == flext_cli.c.Cli.ProcessOutputMode.BYTES:
                return flext_cli.r[p.Cli.CommandOutput].ok(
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
                return flext_cli.r[p.Cli.CommandOutput].fail(
                    f"non-UTF-8 output from {shlex.join(list(cmd))}: {exc}",
                    exception=exc,
                )
            return flext_cli.r[p.Cli.CommandOutput].ok(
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
                return flext_cli.r[p.Cli.CommandOutput].ok(output)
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
            return flext_cli.r[p.Cli.CommandOutput].fail(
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
                m.Cli.RuntimeProcessRequest.model_validate({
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

    @classmethod
    @overload
    def run(
        cls,
        cmd: Sequence[str],
        request: p.Cli.RunRequest | None = None,
    ) -> p.Result[p.Cli.CommandOutput]: ...

    @classmethod
    @overload
    @deprecated(
        "compat: u.Cli.run(cwd=, timeout=, capture=, options=) -> "
        "u.Cli.run(cmd, request); "
        "fix: u.Cli.run(cmd, m.Cli.RunRequest(cwd=..., timeout=...))",
    )
    def run(
        cls,
        cmd: Sequence[str],
        request: None = None,
        *,
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        capture: bool = True,
        options: p.Cli.ProcessOptions | None = None,
    ) -> p.Result[p.Cli.CommandOutput]: ...

    @classmethod
    def run(
        cls,
        cmd: Sequence[str],
        request: p.Cli.RunRequest | None = None,
        **legacy: t.Cli.CliValue | p.Cli.ProcessOptions | Path | None,
    ) -> p.Result[p.Cli.CommandOutput]:
        """Run one child process as ``request`` declares.

        ``request.output`` selects TEXT (decoded UTF-8, the default), BYTES
        (``stdout_bytes``/``stderr_bytes``), FILE (``output_file`` and the
        optional ``stderr_file``) or INHERIT (the caller's streams). With
        ``request.check`` (the default) a non-zero, timed-out or interrupted
        child fails with its typed outcome in ``error_data``; without it the
        outcome is returned as success.

        ``cwd``, ``timeout``, ``capture`` and ``options`` are the deprecated
        legacy keywords of the previous ``run`` (ADR-028 Decision 7), validated
        through ``m.Cli.RunLegacyKeywords``. They fill the request only when
        ``request`` is omitted and keep the previous behavior: the exit is
        checked and ``capture=False`` inherits the caller's streams. An unknown
        keyword, or any legacy key next to ``request`` (even as ``None``),
        fails with ``c.Cli.ERROR_CODE_RUN_LEGACY_KEYWORDS``. Build the
        ``m.Cli.RunRequest`` instead.

        Returns:
            The command payload carrying the causal ``outcome`` and duration.

        """

        def refused(detail: str) -> p.Result[p.Cli.CommandOutput]:
            return flext_cli.r[p.Cli.CommandOutput].fail(
                f"u.Cli.run: {detail}",
                error_code=flext_cli.c.Cli.ERROR_CODE_RUN_LEGACY_KEYWORDS,
                error_data={
                    flext_cli.c.Cli.RUN_LEGACY_KEYWORDS_KEY: ", ".join(sorted(legacy))
                },
            )

        if request is not None:
            return (
                refused("legacy keywords cannot be combined with a request")
                if legacy
                else cls._compose_run(
                    cmd,
                    m.Cli.RunRequest.model_validate(request, from_attributes=True),
                )
            )
        return flext_cli.r.create_from_callable(
            lambda: m.Cli.RunLegacyKeywords.model_validate(legacy),
        ).fold(
            refused,
            lambda keywords: cls._compose_run(
                cmd,
                cls._legacy_request(keywords),
            ),
        )

    @classmethod
    def _legacy_request(cls, keywords: m.Cli.RunLegacyKeywords) -> m.Cli.RunRequest:
        """Map the validated legacy keywords onto the request they stood for.

        Returns:
            The request equivalent to the previous ``run`` call.

        """
        launch = (
            m.Cli.ProcessOptions.model_validate(keywords.options, from_attributes=True)
            if keywords.options is not None
            else m.Cli.ProcessOptions()
        )
        return m.Cli.RunRequest.model_validate({
            **dict(launch),
            "cwd": keywords.cwd,
            "timeout": keywords.timeout,
            "output": (
                flext_cli.c.Cli.ProcessOutputMode.TEXT
                if keywords.capture
                else flext_cli.c.Cli.ProcessOutputMode.INHERIT
            ),
        })

    @classmethod
    def _forwarded_request(
        cls,
        options: p.Cli.ProcessOptions | None,
        shape: m.Cli.RunRequest,
    ) -> m.Cli.RunRequest:
        """Merge deprecated launch ``options`` into the request ``shape``.

        Returns:
            The validated request equivalent to the deprecated call.

        """
        launch = (
            m.Cli.ProcessOptions.model_validate(options, from_attributes=True)
            if options is not None
            else m.Cli.ProcessOptions()
        )
        return m.Cli.RunRequest.model_validate({
            **dict(launch),
            **shape.model_dump(
                include={"cwd", "timeout", "check", "output", "output_file"},
            ),
        })

    @classmethod
    @deprecated(
        "compat: u.Cli.run_raw -> u.Cli.run; "
        "fix: u.Cli.run(cmd, m.Cli.RunRequest(check=False, ...))",
    )
    def run_raw(
        cls,
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
        capture: bool = True,
    ) -> p.Result[p.Cli.CommandOutput]:
        """Forward to ``run`` without the exit check.

        Returns:
            The ``run`` result.

        """
        return cls.run(
            cmd,
            cls._forwarded_request(
                options,
                m.Cli.RunRequest(
                    cwd=cwd,
                    timeout=timeout,
                    check=False,
                    output=(
                        flext_cli.c.Cli.ProcessOutputMode.TEXT
                        if capture
                        else flext_cli.c.Cli.ProcessOutputMode.INHERIT
                    ),
                ),
            ),
        )

    @classmethod
    @deprecated(
        "compat: u.Cli.run_checked -> u.Cli.run; "
        "fix: u.Cli.run(cmd, request).map(lambda _: True)",
    )
    def run_checked(
        cls,
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
        capture: bool = True,
    ) -> p.Result[bool]:
        """Forward to ``run`` and keep only the success flag.

        Returns:
            ``True`` when ``run`` succeeds, otherwise its failure.

        """
        return cls.run(
            cmd,
            cls._forwarded_request(
                options,
                m.Cli.RunRequest(
                    cwd=cwd,
                    timeout=timeout,
                    check=True,
                    output=(
                        flext_cli.c.Cli.ProcessOutputMode.TEXT
                        if capture
                        else flext_cli.c.Cli.ProcessOutputMode.INHERIT
                    ),
                ),
            ),
        ).map(lambda _: True)

    @classmethod
    @deprecated(
        "compat: u.Cli.run_live -> u.Cli.run; "
        "fix: u.Cli.run(cmd, m.Cli.RunRequest(output=c.Cli.ProcessOutputMode.INHERIT))",
    )
    def run_live(
        cls,
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
    ) -> p.Result[p.Cli.CommandOutput]:
        """Forward to ``run`` with inherited streams.

        Returns:
            The ``run`` result.

        """
        return cls.run(
            cmd,
            cls._forwarded_request(
                options,
                m.Cli.RunRequest(
                    cwd=cwd,
                    timeout=timeout,
                    check=True,
                    output=flext_cli.c.Cli.ProcessOutputMode.INHERIT,
                ),
            ),
        )

    @classmethod
    @deprecated(
        "compat: u.Cli.capture -> u.Cli.run; "
        "fix: u.Cli.run(cmd, request).map(lambda out: out.stdout.strip())",
    )
    def capture(
        cls,
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
    ) -> p.Result[str]:
        """Forward to ``run`` and keep the stripped stdout.

        Returns:
            The stripped stdout, or the ``run`` failure.

        """
        return cls.run(
            cmd,
            cls._forwarded_request(
                options,
                m.Cli.RunRequest(
                    cwd=cwd,
                    timeout=timeout,
                    check=True,
                    output=flext_cli.c.Cli.ProcessOutputMode.TEXT,
                ),
            ),
        ).map(lambda output: output.stdout.strip())

    @classmethod
    @deprecated(
        "compat: u.Cli.run_bytes -> u.Cli.run; "
        "fix: u.Cli.run(cmd, m.Cli.RunRequest(check=False, "
        "output=c.Cli.ProcessOutputMode.BYTES))",
    )
    def run_bytes(
        cls,
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
    ) -> p.Result[p.Cli.CommandBytesOutput]:
        """Forward to ``run`` with byte-exact output and no exit check.

        Returns:
            The byte-exact payload, or the ``run`` failure.

        """
        return cls.run(
            cmd,
            cls._forwarded_request(
                options,
                m.Cli.RunRequest(
                    cwd=cwd,
                    timeout=timeout,
                    check=False,
                    output=flext_cli.c.Cli.ProcessOutputMode.BYTES,
                ),
            ),
        ).map(
            lambda output: m.Cli.CommandBytesOutput.model_validate({
                "stdout": output.stdout_bytes,
                "stderr": output.stderr_bytes,
                "outcome": output.outcome,
                "duration": output.duration,
            }),
        )

    @classmethod
    @deprecated(
        "compat: u.Cli.run_to_file -> u.Cli.run; "
        "fix: u.Cli.run(cmd, m.Cli.RunRequest(check=False, "
        "output=c.Cli.ProcessOutputMode.FILE, output_file=path))",
    )
    def run_to_file(
        cls,
        cmd: Sequence[str],
        output_file: t.Cli.TextPath,
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
    ) -> p.Result[p.Cli.ProcessOutcome]:
        """Forward to ``run`` with durable file output and no exit check.

        Returns:
            The process outcome, or the ``run`` failure.

        """
        return cls.run(
            cmd,
            cls._forwarded_request(
                options,
                m.Cli.RunRequest(
                    cwd=cwd,
                    timeout=timeout,
                    check=False,
                    output=flext_cli.c.Cli.ProcessOutputMode.FILE,
                    output_file=output_file,
                ),
            ),
        ).map(lambda output: output.outcome)


__all__: list[str] = ["FlextCliUtilitiesRuntimeCommands"]
