"""Byte-exact process stream mirroring for ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import selectors
import threading
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import MutableSequence
    from typing import IO, BinaryIO, ClassVar

    from flext_cli import p


class FlextCliUtilitiesRuntimeProcessStream:
    """Route child bytes to captured, durable, and live output owners."""

    _STREAM_CHUNK_BYTES: ClassVar[int] = 64 * 1024
    _STREAM_POLL_SECONDS: ClassVar[float] = 0.01

    @staticmethod
    def _pump_process_input(
        sink: BinaryIO,
        payload: bytes,
        failures: MutableSequence[str],
        wake: threading.Event,
    ) -> None:
        """Write every input byte to the child pipe, then publish EOF."""
        remaining = memoryview(payload)
        try:
            while remaining:
                written = sink.write(remaining)
                if written <= 0:
                    failures.append("stdin write made no progress")
                    return
                remaining = remaining[written:]
        except BrokenPipeError:
            # Why: the child stopped reading stdin early (exited or was
            # killed) -- an expected end for the writer, not an execution
            # failure; wake immediately instead of waiting for `finally`.
            wake.set()
        except (OSError, ValueError) as exc:
            failures.append(f"stdin write error: {exc}")
        finally:
            try:
                sink.close()
            except (OSError, ValueError) as exc:
                failures.append(f"stdin close error: {exc}")
            wake.set()

    @classmethod
    def _pump_process_output(
        cls,
        source: IO[bytes],
        target: p.Cli.RuntimeOutputTarget,
        state: p.Cli.RuntimeProcessState,
    ) -> None:
        """Own one child pipe until EOF and preserve each byte exactly once."""
        live_available = target.live_fd is not None
        try:
            os.set_blocking(source.fileno(), False)
        except (OSError, ValueError) as exc:
            state.failures.append(f"output read error: {exc}")
            state.wake.set()
            return
        try:
            while True:
                chunk = cls._read_process_chunk(source, state)
                if chunk is None:
                    return
                if target.durable_log is not None:
                    durable_error = cls._write_durable_chunk(target.durable_log, chunk)
                    if durable_error is not None:
                        state.failures.append(durable_error)
                        return
                if target.captured_output is not None:
                    target.captured_output.extend(chunk)
                if live_available and target.live_fd is not None:
                    live_available = cls._write_live_chunk(
                        target.live_fd,
                        chunk,
                        state.pump_stop,
                        state.failures,
                    )
        finally:
            state.wake.set()

    @classmethod
    def _read_process_chunk(
        cls,
        source: IO[bytes],
        state: p.Cli.RuntimeProcessState,
    ) -> bytes | None:
        """Read the next chunk; ``None`` at EOF, on a read error, or once stopped.

        The pipe is non-blocking so a stop request is honoured after every
        byte already in the pipe was read, even while a descendant that
        escaped the owned boundary keeps the write end open.

        Returns:
            The next chunk, or ``None`` when the pump must end.

        """
        while True:
            try:
                chunk: bytes | None = source.read(cls._STREAM_CHUNK_BYTES)
            except (OSError, ValueError) as exc:
                state.failures.append(f"output read error: {exc}")
                return None
            if chunk is not None:
                return chunk or None
            if state.pump_stop.is_set():
                return None
            try:
                cls._await_readable(source, state)
            except (OSError, ValueError) as exc:
                state.failures.append(f"output wait error: {exc}")
                return None

    @classmethod
    def _await_readable(
        cls,
        source: IO[bytes],
        state: p.Cli.RuntimeProcessState,
    ) -> None:
        """Sleep until the pipe has data or a stop was requested, at no idle cost.

        Why poll: select() refuses every descriptor at or above FD_SETSIZE
        (1024), and a caller that holds a large pinned transaction opens its
        child pipes beyond it. poll() has no descriptor-number ceiling.
        """
        if state.pump_wake_fds is None:
            state.pump_stop.wait(cls._STREAM_POLL_SECONDS)
            return
        with selectors.DefaultSelector() as selector:
            _ = selector.register(source, selectors.EVENT_READ)
            _ = selector.register(state.pump_wake_fds[0], selectors.EVENT_READ)
            _ = selector.select()

    @staticmethod
    def _request_pump_stop(state: p.Cli.RuntimeProcessState) -> None:
        """Ask every output pump to end once the pipe holds no more bytes."""
        state.pump_stop.set()
        if state.pump_wake_fds is not None:
            try:
                _ = os.write(state.pump_wake_fds[1], b"\0")
            except OSError as exc:
                state.failures.append(f"output pump wake error: {exc}")

    @staticmethod
    def _write_durable_chunk(
        durable_log: p.Cli.RuntimeBinaryStream,
        chunk: bytes,
    ) -> str | None:
        remaining = memoryview(chunk)
        try:
            while remaining:
                written = durable_log.write(remaining)
                if written is None or written <= 0:
                    return "durable log write made no progress"
                remaining = remaining[written:]
            durable_log.flush()
        except (OSError, ValueError) as exc:
            return f"durable log write error: {exc}"
        return None

    @classmethod
    def _write_live_chunk(
        cls,
        live_fd: int,
        chunk: bytes,
        stop: threading.Event,
        diagnostics: MutableSequence[str],
    ) -> bool:
        remaining = memoryview(chunk)
        while remaining and not stop.is_set():
            try:
                written = os.write(live_fd, remaining)
            except BlockingIOError:
                stop.wait(cls._STREAM_POLL_SECONDS)
                continue
            except (OSError, ValueError) as exc:
                diagnostics.append(f"live output unavailable: {exc}")
                return False
            if written <= 0:
                diagnostics.append("live output write made no progress")
                return False
            remaining = remaining[written:]
        if remaining:
            diagnostics.append("live output mirror stopped after durable persistence")
            return False
        return True


__all__: list[str] = ["FlextCliUtilitiesRuntimeProcessStream"]
