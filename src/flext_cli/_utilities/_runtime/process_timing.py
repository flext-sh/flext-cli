"""Deadline normalization for the canonical contained process lifecycle.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import shlex
from typing import TYPE_CHECKING

from flext_core import r

import flext_cli

if TYPE_CHECKING:
    from flext_cli import p


class FlextCliUtilitiesRuntimeProcessTiming:
    """Resolve relative and absolute deadlines through one policy owner."""

    @staticmethod
    def _resolve_process_timing(
        request: p.Cli.RuntimeProcessRequest,
        started: float,
        *,
        on_main_thread: bool,
    ) -> p.Result[flext_cli.m.Cli.RuntimeProcessTiming]:
        timeout, deadline = request.timeout, request.deadline
        if timeout is not None and deadline is not None:
            return r[flext_cli.m.Cli.RuntimeProcessTiming].fail(
                "timeout and deadline are mutually exclusive",
            )
        output_error = (
            FlextCliUtilitiesRuntimeProcessTiming._process_output_policy_error(
                request,
                on_main_thread=on_main_thread,
            )
        )
        if output_error is not None:
            return r[flext_cli.m.Cli.RuntimeProcessTiming].fail(output_error)
        absolute_deadline: float | None = None
        grace_seconds = 0.0

        if deadline is not None:
            absolute_deadline = deadline.expires_at_monotonic
            grace_seconds = deadline.termination_grace_seconds

        elif timeout is not None:
            if timeout <= 0:
                return r[flext_cli.m.Cli.RuntimeProcessTiming].fail(
                    f"timeout {timeout}s: {shlex.join(list(request.cmd))}",
                )
            absolute_deadline = started + timeout
            grace_seconds = min(max(timeout * 0.1, 0.05), timeout * 0.5)
        if absolute_deadline is not None:
            remaining = absolute_deadline - started
            if remaining <= 0 or grace_seconds <= 0 or grace_seconds >= remaining:
                return r[flext_cli.m.Cli.RuntimeProcessTiming].fail(
                    "process deadline must leave a positive grace reserve",
                )
        return r[flext_cli.m.Cli.RuntimeProcessTiming].ok(
            flext_cli.m.Cli.RuntimeProcessTiming(
                absolute_deadline=absolute_deadline,
                grace_seconds=grace_seconds,
            ),
        )

    @staticmethod
    def _shares_output_destination(
        request: p.Cli.RuntimeProcessRequest,
    ) -> bool:
        """Report whether stdout and stderr resolve to one filesystem leaf.

        Returns:
            Whether both destinations exist and resolve to the same leaf.

        """
        if request.output_path is None or request.stderr_path is None:
            return False
        if request.output_path.resolve() == request.stderr_path.resolve():
            return True
        return (
            request.output_path.exists()
            and request.stderr_path.exists()
            and request.output_path.samefile(request.stderr_path)
        )

    @staticmethod
    def _process_output_policy_error(
        request: p.Cli.RuntimeProcessRequest,
        *,
        on_main_thread: bool,
    ) -> str | None:
        error: str | None = None
        if request.live and request.output_path is None:
            error = "live output requires a durable output path"
        elif request.heartbeat_seconds is not None and not request.live:
            error = "process heartbeat requires live output"
        elif request.heartbeat_seconds is not None and not (
            0
            < request.heartbeat_seconds
            < flext_cli.c.Cli.CLI_PROCESS_HEARTBEAT_MAX_SECONDS
        ):
            error = (
                "process heartbeat interval must be greater than zero and below "
                f"{flext_cli.c.Cli.CLI_PROCESS_HEARTBEAT_MAX_SECONDS:g} seconds"
            )
        elif request.capture_output and request.output_path is not None:
            error = "captured and durable output are mutually exclusive"
        elif request.stderr_path is not None and request.output_path is None:
            error = "Separate stderr requires a durable stdout destination"
        elif FlextCliUtilitiesRuntimeProcessTiming._shares_output_destination(
            request,
        ):
            error = "Process stdout and stderr destinations must be distinct"
        elif (request.live or request.deadline is not None) and not on_main_thread:
            # ``on_main_thread`` is true on the main thread and inside a
            # process signal wave, the two owners of operator-signal forwarding.
            error = (
                "live/deadline process execution requires the main interpreter "
                "thread or an active process signal wave"
            )
        return error


__all__: list[str] = ["FlextCliUtilitiesRuntimeProcessTiming"]
