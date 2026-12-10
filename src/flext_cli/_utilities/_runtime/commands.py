"""The one public command verb of ``u.Cli`` runtime.

``run`` is the only way to execute a host process. Every former variant is a
parameter of it: ``check`` (require a zero exit), ``capture`` (keep streams in
memory or inherit them live), ``output_file`` (spool exact bytes to disk),
``start_new_session`` (own the child's process group) and ``returns`` (the
payload the caller reads). One engine executes all of them.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import shlex
from collections.abc import Sequence
from typing import TYPE_CHECKING, Literal, Unpack, overload

from flext_core import r

from flext_cli import c, p, t
from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessOutcome


class FlextCliUtilitiesRuntimeCommands(
    FlextCliUtilitiesRuntimeProcessOutcome,
):
    """Route every command request to the single engine owner."""

    if TYPE_CHECKING:

        @classmethod
        def _run_text(
            cls,
            cmd: Sequence[str],
            cwd: t.Cli.TextPath | None,
            timeout: int | None,
            options: p.Cli.ProcessOptions | None,
            *,
            capture: bool,
        ) -> p.Result[p.Cli.CommandOutput]: ...

        @classmethod
        def _run_bytes(
            cls,
            cmd: Sequence[str],
            cwd: t.Cli.TextPath | None,
            timeout: int | None,
            options: p.Cli.ProcessOptions | None,
        ) -> p.Result[p.Cli.CommandBytesOutput]: ...

        @classmethod
        def _run_to_file(
            cls,
            cmd: Sequence[str],
            output_file: t.Cli.TextPath,
            cwd: t.Cli.TextPath | None,
            timeout: int | None,
            options: p.Cli.ProcessOptions | None,
        ) -> p.Result[p.Cli.CommandBytesOutput]: ...

        @classmethod
        def _process_start(
            cls,
            cmd: Sequence[str],
            cwd: t.Cli.TextPath | None,
            options: p.Cli.ProcessOptions | None,
            *,
            capture: bool,
            start_new_session: bool,
        ) -> p.Result[p.Cli.ManagedProcess]: ...

    @overload
    @classmethod
    def run(
        cls,
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
        capture: bool = True,
        check: bool = True,
        output_file: t.Cli.TextPath,
        start_new_session: bool = False,
        returns: Literal["output"] = "output",
    ) -> p.Result[p.Cli.ProcessOutcome]: ...

    @overload
    @classmethod
    def run(
        cls,
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
        capture: bool = True,
        check: bool = True,
        output_file: None = None,
        start_new_session: bool = False,
        returns: Literal["output"] = "output",
    ) -> p.Result[p.Cli.CommandOutput]: ...

    @overload
    @classmethod
    def run(
        cls,
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
        capture: bool = True,
        check: bool = True,
        output_file: None = None,
        start_new_session: bool = False,
        returns: Literal["bytes"],
    ) -> p.Result[p.Cli.CommandBytesOutput]: ...

    @overload
    @classmethod
    def run(
        cls,
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
        capture: bool = True,
        check: bool = True,
        output_file: None = None,
        start_new_session: bool = False,
        returns: Literal["process"],
    ) -> p.Result[p.Cli.ManagedProcess]: ...

    @overload
    @classmethod
    def run(
        cls,
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
        capture: bool = True,
        check: bool = True,
        output_file: None = None,
        start_new_session: bool = False,
        returns: Literal["ok"],
    ) -> p.Result[bool]: ...

    @overload
    @classmethod
    def run(
        cls,
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
        capture: bool = True,
        check: bool = True,
        output_file: None = None,
        start_new_session: bool = False,
        returns: Literal["stdout"],
    ) -> p.Result[str]: ...

    @classmethod
    def run(
        cls,
        cmd: Sequence[str],
        cwd: t.Cli.TextPath | None = None,
        timeout: int | None = None,
        *,
        options: p.Cli.ProcessOptions | None = None,
        **behavior: Unpack[t.Cli.RunBehavior],
    ) -> (
        p.Result[p.Cli.CommandOutput]
        | p.Result[p.Cli.CommandBytesOutput]
        | p.Result[p.Cli.ProcessOutcome]
        | p.Result[p.Cli.ManagedProcess]
        | p.Result[bool]
        | p.Result[str]
    ):
        """Execute one host command; every behavior is a parameter.

        A checked run fails a non-zero, timed-out or interrupted child with
        its typed outcome in ``error_data`` (``c.Cli.PROCESS_EXIT_CODE_KEY``,
        ``PROCESS_TIMED_OUT_KEY``, ``PROCESS_FORWARDED_SIGNAL_KEY``); a
        completed non-zero child without a timeout has
        ``c.Cli.ERROR_CODE_PROCESS_EXIT``. An unchecked run reports the
        outcome as data. ``returns="process"`` starts the child and hands
        back its live handle without waiting, so ``check`` does not apply.

        Returns:
            The payload selected by ``returns`` (or the outcome when
            ``output_file`` spools the streams).

        """
        capture = behavior.get("capture", True)
        check = behavior.get("check", True)
        output_file = behavior.get("output_file")
        returns = behavior.get("returns", "output")
        if returns == "process":
            return cls._process_start(
                cmd,
                cwd,
                options,
                capture=capture,
                start_new_session=behavior.get("start_new_session", False),
            )
        if output_file is not None:
            return (
                cls
                ._run_to_file(cmd, output_file, cwd, timeout, options)
                .flat_map(lambda output: cls._checked(cmd, output, check=check))
                .map(lambda output: output.outcome)
            )
        if returns == "bytes":
            return cls._run_bytes(cmd, cwd, timeout, options).flat_map(
                lambda output: cls._checked(cmd, output, check=check),
            )
        ran = cls._run_text(cmd, cwd, timeout, options, capture=capture).flat_map(
            lambda output: cls._checked(cmd, output, check=check),
        )
        if returns == "ok":
            return ran.map(lambda _: True)
        if returns == "stdout":
            return ran.map(lambda output: output.stdout.strip())
        return ran

    @classmethod
    def _checked[T: (p.Cli.CommandOutput, p.Cli.CommandBytesOutput)](
        cls,
        cmd: Sequence[str],
        output: T,
        *,
        check: bool,
    ) -> p.Result[T]:
        """Fail a checked run whose child did not exit zero.

        Returns:
            The output unchanged, or the typed failure of a checked run.

        """
        if not check or cls.process_succeeded(output.outcome):
            return r[T].ok(output)
        streams = (output.stderr, output.stdout)
        detail = "\n".join(
            filter(
                None,
                (
                    (
                        stream.decode("utf-8", "replace")
                        if isinstance(stream, bytes)
                        else stream
                    ).strip()
                    for stream in streams
                ),
            ),
        )
        return r[T].fail(
            f"failed ({output.outcome.raw_return_code}): "
            f"{shlex.join(list(cmd))}: "
            f"timed_out={output.outcome.timed_out}, "
            f"forwarded_signal={output.outcome.forwarded_signal}: {detail}",
            error_code=(
                c.Cli.ERROR_CODE_PROCESS_EXIT
                if output.outcome.raw_return_code != c.Cli.EXIT_CODE_SUCCESS
                and not output.outcome.timed_out
                else None
            ),
            error_data={
                c.Cli.PROCESS_EXIT_CODE_KEY: output.outcome.raw_return_code,
                c.Cli.PROCESS_TIMED_OUT_KEY: output.outcome.timed_out,
                c.Cli.PROCESS_FORWARDED_SIGNAL_KEY: output.outcome.forwarded_signal,
            },
        )


__all__: list[str] = ["FlextCliUtilitiesRuntimeCommands"]
