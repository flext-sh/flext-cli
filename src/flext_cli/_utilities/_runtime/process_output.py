"""Output-pipe ownership for the canonical contained process lifecycle.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import threading
from typing import IO, TYPE_CHECKING

import flext_cli
from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessThreads

if TYPE_CHECKING:
    from flext_cli import p


class FlextCliUtilitiesRuntimeProcessOutput(
    FlextCliUtilitiesRuntimeProcessThreads,
):
    """Attach every requested child pipe to exactly one bounded pump."""

    @classmethod
    def _start_process_output(
        cls,
        process: p.Cli.ProcessHandle,
        state: p.Cli.RuntimeProcessState,
        plan: p.Cli.RuntimeOutputPlan,
    ) -> tuple[tuple[threading.Thread, IO[bytes]], ...]:
        capture_output, live_fds = plan.capture_output, plan.live_fds
        combine_output = state.durable_log is not None and state.durable_stderr is None
        pump_streams: list[tuple[threading.Thread, IO[bytes]]] = []
        if os.name != "nt":
            # Why: select cannot wait on Windows pipes; there the pumps poll.
            state.pump_wake_fds = os.pipe()
            for wake_fd in state.pump_wake_fds:
                state.stack.callback(os.close, wake_fd)
        for source, sink, captured, live_fd, channel in zip(
            (process.stdout, process.stderr),
            (state.durable_log, state.durable_stderr),
            (state.stdout_output, state.stderr_output),
            live_fds,
            ("stdout", "stderr"),
            strict=True,
        ):
            required = sink is not None or (
                capture_output and not (combine_output and channel == "stderr")
            )
            if source is None:
                if required:
                    state.failures.append(f"process {channel} is not available")
                continue
            state.stack.callback(source.close)
            pump = threading.Thread(
                target=cls._pump_process_output,
                args=(
                    source,
                    flext_cli.m.Cli.RuntimeOutputTarget(
                        durable_log=sink,
                        captured_output=captured if capture_output else None,
                        live_fd=live_fd,
                    ),
                    state,
                ),
                name=(
                    "flext-cli-process-output"
                    if combine_output and channel == "stdout"
                    else f"flext-cli-process-{channel}"
                ),
                daemon=False,
            )
            pump.start()
            pump_streams.append((pump, source))
        return tuple(pump_streams)


__all__: list[str] = ["FlextCliUtilitiesRuntimeProcessOutput"]
