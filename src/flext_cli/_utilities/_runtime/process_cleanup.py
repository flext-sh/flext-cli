"""Signal forwarding and deterministic streamed-process cleanup.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import signal
import threading
import time
from collections.abc import Callable, Generator, MutableMapping, MutableSequence
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, nullcontext
from contextvars import copy_context
from functools import partial
from typing import TYPE_CHECKING

from flext_core import r, u

import flext_cli
from flext_cli import p, t
from flext_cli._utilities._runtime import (
    FlextCliUtilitiesRuntimeProcessMonitor,
    FlextCliUtilitiesRuntimeProcessThreads,
)

if TYPE_CHECKING:
    from collections.abc import Sequence
    from types import FrameType


class FlextCliUtilitiesRuntimeProcessCleanup(
    FlextCliUtilitiesRuntimeProcessMonitor,
    FlextCliUtilitiesRuntimeProcessThreads,
):
    """Forward signals, kill descendants, reap root, and drain output."""


    class SignalWave:
        """One wave of worker-thread lifecycles sharing main-thread signal forwarding.

        The owner installs the operator-signal handlers on the main thread
        and broadcasts each received signal; every worker lifecycle started
        with this wave subscribes its own signal record and wake event, and
        its monitor forwards the signal to the process group it owns.
        """

        def __init__(self) -> None:
            """Start the wave with no subscribed lifecycle."""
            self._lock = threading.Lock()
            self._subscribers: MutableMapping[
                int, tuple[MutableSequence[int], threading.Event]
            ] = {}

        def subscribe(
            self,
            received_signals: MutableSequence[int],
            wake: threading.Event,
        ) -> Callable[[], None]:
            """Deliver each received signal to one lifecycle until unsubscribed.

            Returns:
                The callback that removes the subscription at lifecycle cleanup.

            """
            key = id(received_signals)
            with self._lock:
                self._subscribers[key] = (received_signals, wake)
            return partial(self._unsubscribe, key)

        def broadcast(self, signal_number: int) -> None:
            """Deliver one operator signal to every subscribed lifecycle."""
            with self._lock:
                subscribers = tuple(self._subscribers.values())
            for received_signals, wake in subscribers:
                received_signals.append(signal_number)
                wake.set()

        def _unsubscribe(self, key: int) -> None:
            """Remove one lifecycle from the wave."""
            with self._lock:
                self._subscribers.pop(key, None)

    @classmethod
    @contextmanager
    def process_signal_wave(cls) -> Generator[p.Cli.SignalWave]:
        """Own operator-signal forwarding for lifecycles run in worker threads.

        Signal handlers install only on the main interpreter thread, so the
        main thread installs them once and yields the wave every worker
        lifecycle receives explicitly. Timeout and cleanup semantics stay per
        lifecycle.

        Yields:
            The wave to pass to the worker-thread lifecycles.

        Raises:
            RuntimeError: If entered off the main interpreter thread.

        """
        if threading.current_thread() is not threading.main_thread():
            msg = "a process signal wave must be owned by the main interpreter thread"
            raise RuntimeError(msg)
        wave = cls.SignalWave()
        received: MutableSequence[int] = []
        restore_handlers = cls._install_forwarding_handlers(
            received,
            on_signal=wave.broadcast,
        )
        try:
            yield wave
        finally:
            failures = cls._restore_forwarding_handlers(restore_handlers)
            if failures:
                msg = "; ".join(failures)
                raise RuntimeError(msg)

    @classmethod
    def run_in_signal_wave[T](
        cls,
        tasks: Sequence[Callable[[p.Cli.SignalWave], T]],
        *,
        max_workers: int,
        signal_wave: p.Cli.SignalWave | None = None,
    ) -> tuple[T, ...]:
        """Run independent tasks concurrently, each receiving its signal wave.

        Without ``signal_wave`` the call owns a new wave on the main thread;
        a task of an outer wave passes that wave to run nested tasks in it.
        Each task runs with a copy of the caller's context. The first task
        exception escapes in task order.

        Returns:
            Every task's result, in task order.

        """
        with (
            (
                cls.process_signal_wave()
                if signal_wave is None
                else nullcontext(signal_wave)
            ) as wave,
            ThreadPoolExecutor(max_workers=max_workers) as pool,
        ):
            futures = tuple(
                pool.submit(copy_context().run, task, wave) for task in tasks
            )
            return tuple(future.result() for future in futures)

    @staticmethod
    @contextmanager
    def process_deadline_scope(
        deadline: p.Cli.ProcessDeadline | None,
    ) -> Generator[None]:
        """Bound the calling process by one absolute deadline.

        The kernel one-shot timer fires on the main thread
        ``termination_grace_seconds`` before the deadline. Its handler only
        raises ``SystemExit`` with ``PROCESS_TIMEOUT_EXIT_CODE``: the unwinding
        lifecycle cleanup terminates and reaps its owned process group, as
        ``timeout(1)`` would leave them. Without a deadline nothing is armed,
        and only ``process_deadline_expire`` ends the scope the same way.

        Yields:
            Nothing; the deadline holds until the block exits.

        Raises:
            RuntimeError: If entered off the main interpreter thread.

        """
        if threading.current_thread() is not threading.main_thread():
            msg = "a process deadline must be owned by the main interpreter thread"
            raise RuntimeError(msg)

        def expire(_signal_number: int, _frame: FrameType | None) -> None:
            # The kernel timer handler only ends the scope: SystemExit unwinds
            # the lifecycle, whose cleanup terminates and reaps the owned
            # process group. Calling the forwarding handler here would run
            # lock-taking code inside a signal handler and can deadlock.
            raise SystemExit(flext_cli.c.Cli.PROCESS_TIMEOUT_EXIT_CODE)

        previous = signal.signal(signal.SIGALRM, expire)
        if deadline is not None:
            signal.setitimer(
                signal.ITIMER_REAL,
                max(
                    deadline.expires_at_monotonic
                    - deadline.termination_grace_seconds
                    - time.monotonic(),
                    flext_cli.c.Cli.PROCESS_DEADLINE_EXPIRE_NOW_SECONDS,
                ),
            )
        try:
            yield
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, previous)

    @staticmethod
    def process_deadline_expire() -> None:
        """End the active process deadline scope now, through the same handler."""
        signal.setitimer(
            signal.ITIMER_REAL, flext_cli.c.Cli.PROCESS_DEADLINE_EXPIRE_NOW_SECONDS
        )

    @staticmethod
    def process_forwarded_signals() -> tuple[signal.Signals, ...]:
        """Select the operator signals supported by the native process supervisor.

        Returns:
            The platform-qualified signals forwarded to owned child lifecycles.

        """
        forwarded = (signal.SIGINT, signal.SIGTERM)
        if os.name != "nt" and hasattr(signal, "SIGHUP"):
            forwarded = (*forwarded, signal.SIGHUP)
        return forwarded

    @classmethod
    def _install_forwarding_handlers(
        cls,
        received_signals: MutableSequence[int],
        *,
        on_signal: Callable[[int], None] | None = None,
    ) -> MutableSequence[Callable[[], None]]:
        """Capture operator signals before opening the containment window.

        ``on_signal`` additionally delivers each signal to the subscribers of
        a signal wave. On return every ``process_forwarded_signals`` handler is
        installed; on failure the partial installation is already restored.

        Returns:
            The callbacks that restore the original parent signal handlers.

        Raises:
            OSError: If a ``(OSError, ValueError)`` is caught.
            ValueError: If a ``(OSError, ValueError)`` is caught.

        """
        restore_handlers: MutableSequence[Callable[[], None]] = []
        observers: MutableSequence[tuple[int, p.Cli.ParentSignalObserver]] = []
        stop_dispatch = threading.Event()

        def forward(
            previous: t.Cli.SignalHandler | p.Cli.ParentSignalObserver,
            signal_number: int,
            _frame: FrameType | None,
        ) -> None:
            # A Python handler runs between bytecodes of the main thread, which
            # may hold any lock at that moment: it only records the signal.
            # Waiters observe the record within c.Cli.PROCESS_WAKE_POLL_SECONDS
            # and the deferred dispatcher delivers the wave and parent-observer
            # callbacks outside the handler.
            received_signals.append(signal_number)
            if isinstance(previous, p.Cli.ParentSignalObserver):
                observers.append((signal_number, previous))

        try:
            for signal_number in cls.process_forwarded_signals():
                previous: t.Cli.SignalHandler = signal.getsignal(signal_number)
                signal.signal(signal_number, partial(forward, previous))
                restore_handlers.append(
                    partial(cls._restore_signal_handler, int(signal_number), previous),
                )
        except (OSError, ValueError):
            for restore in reversed(restore_handlers):
                restore()
            raise
        if on_signal is not None or observers:
            threading.Thread(
                target=cls._dispatch_deferred_signals,
                args=(received_signals, on_signal, observers, stop_dispatch),
                name="flext-cli-signal-dispatch",
                daemon=True,
            ).start()
            restore_handlers.insert(0, stop_dispatch.set)
        return restore_handlers

    @staticmethod
    def _dispatch_deferred_signals(
        received_signals: Sequence[int],
        on_signal: Callable[[int], None] | None,
        observers: Sequence[tuple[int, p.Cli.ParentSignalObserver]],
        stop: threading.Event,
    ) -> None:
        """Deliver recorded signals to wave and parent-observer subscribers.

        Runs in its own thread, never in a signal handler, so every callback
        may take locks. It keeps its own cursor: the monitored lifecycle reads
        the same record to forward signals to its owned tree.
        """
        delivered = 0
        while not stop.wait(flext_cli.c.Cli.PROCESS_WAKE_POLL_SECONDS):
            while delivered < len(received_signals):
                signal_number = received_signals[delivered]
                delivered += 1
                if on_signal is not None:
                    on_signal(signal_number)
                for observed, observer in observers:
                    if observed == signal_number:
                        observer.on_operator_signal(signal_number, None)

    @staticmethod
    def _restore_signal_handler(
        signal_number: int,
        handler: t.Cli.SignalHandler,
    ) -> None:
        """Restore the captured handler without exposing the displaced handler."""
        signal.signal(signal_number, handler)

    @staticmethod
    def _restore_forwarding_handlers(
        restore_handlers: Sequence[Callable[[], None]],
    ) -> tuple[str, ...]:
        """Restore parent handlers after child lifecycle completion.

        Returns:
            The resulting ``tuple[str, ...],``.

        """
        failures: MutableSequence[str] = []
        for restore in reversed(restore_handlers):
            try:
                restore()
            except (OSError, ValueError) as exc:
                # Why: cleanup continues across every handler; each failure is
                # propagated as typed causal evidence via r.fail(...).error
                # (silent-failure-broad-except), never silently dropped.
                failures.append(
                    r[str]
                    .fail(f"signal handler restore failed: {exc}", exception=exc)
                    .error
                    or str(exc),
                )
        return tuple(failures)

    @classmethod
    def _reap_and_drain(
        cls,
        process: p.Cli.ProcessHandle,
        waiter: threading.Thread,
        state: p.Cli.RuntimeProcessState,
    ) -> int | None:
        """Kill the owned boundary, reap root, drain output, and prove empty.

        Returns:
            The resulting ``int | None``.

        """
        cleanup_deadline = (
            time.monotonic() + flext_cli.c.Cli.PROCESS_DRAIN_GRACE_SECONDS
        )
        if state.final_deadline is not None and not state.timed_out:
            cleanup_deadline = min(cleanup_deadline, state.final_deadline)
        cls._empty_owned_boundary(
            process,
            state,
            cleanup_deadline,
        )
        waiter.join(cls._remaining(cleanup_deadline))
        if waiter.is_alive():
            state.cleanup_errors.append("process deadline expired before root reaping")
        drain_deadline = time.monotonic() + flext_cli.c.Cli.PROCESS_DRAIN_GRACE_SECONDS
        if state.final_deadline is not None and not state.timed_out:
            drain_deadline = min(drain_deadline, state.final_deadline)
        if state.input_pump is not None:
            cls._drain_stream(
                flext_cli.m.Cli.RuntimePipeDrain(
                    pump=state.input_pump[0],
                    stream=state.input_pump[1],
                    direction="input",
                ),
                state,
                drain_deadline,
            )
        cls._drain_outputs(process, state, drain_deadline)
        return state.return_codes[0] if state.return_codes else process.poll()

    @classmethod
    def _drain_stream(
        cls,
        drain: p.Cli.RuntimePipeDrain,
        state: p.Cli.RuntimeProcessState,
        cleanup_deadline: float,
    ) -> None:
        """Join a pipe pump, close a blocked stream, and preserve causal errors."""
        pump, stream, direction = drain.pump, drain.stream, drain.direction
        pump.join(cls._remaining(cleanup_deadline))
        if pump.is_alive():
            cls._close_drained_stream(stream, direction, state)
            pump.join(cls._remaining(cleanup_deadline))
        if pump.is_alive():
            state.cleanup_errors.append(
                f"process deadline expired before {direction} drain",
            )

    @staticmethod
    def _close_drained_stream(
        stream: p.Cli.RuntimeClosableStream,
        direction: str,
        state: p.Cli.RuntimeProcessState,
    ) -> None:
        try:
            stream.close()
        except (OSError, ValueError) as exc:
            state.cleanup_errors.append(
                r[str]
                .fail(f"process {direction} close error: {exc}", exception=exc)
                .error
                or str(exc),
            )

    @classmethod
    def _drain_outputs(
        cls,
        process: p.Cli.ProcessHandle,
        state: p.Cli.RuntimeProcessState,
        drain_deadline: float,
    ) -> None:
        """Join the output pumps, stop those a held-open pipe keeps waiting.

        After a clean exit 0 with an empty owned boundary, a pump still waiting
        at the deadline has a pipe held open by a descendant that escaped that
        boundary: everything readable is kept, the pumps are stopped, our ends
        closed, and one WARNING names every released stream. A timeout, a
        forwarded signal or a non-zero exit keeps the cleanup error.
        """
        for pump, _ in tuple(state.pump_streams):
            pump.join(cls._remaining(drain_deadline))
        late = tuple(
            (pump, stream) for pump, stream in state.pump_streams if pump.is_alive()
        )
        if not late:
            return
        released = (
            bool(state.return_codes)
            and state.return_codes[0] == 0
            and not state.timed_out
            and not state.received_signals
        )
        holders = cls._pipe_holder_pids(process) if released else ()
        stop_deadline = time.monotonic() + flext_cli.c.Cli.PROCESS_DRAIN_GRACE_SECONDS
        if state.final_deadline is not None:
            stop_deadline = min(stop_deadline, state.final_deadline)
        cls._request_pump_stop(state)
        stopped: list[str] = []
        for pump, stream in late:
            pump.join(cls._remaining(stop_deadline))
            cls._close_drained_stream(stream, "output", state)
            pump.join(cls._remaining(stop_deadline))
            if pump.is_alive() or not released:
                state.cleanup_errors.append(
                    "process deadline expired before output drain",
                )
            else:
                stopped.append(pump.name)
        if stopped:
            u.warning(
                (
                    "process output pipe held open by a descendant outside the "
                    "owned boundary; the process result is kept"
                    if holders
                    else "process output did not drain within the grace; "
                    "the process result is kept"
                ),
                pid=process.pid,
                exit_code=state.return_codes[0],
                streams=stopped,
                holder_pids=list(holders),
            )

    @classmethod
    def _empty_owned_boundary(
        cls,
        process: p.Cli.ProcessHandle,
        state: p.Cli.RuntimeProcessState,
        cleanup_deadline: float,
    ) -> None:
        boundary = cls._process_boundary_empty(process.pid, state.job_handle)
        if boundary.success and boundary.value:
            return
        cls._append_signal_error(
            state.cleanup_errors,
            cls._signal_process_tree(
                process,
                state.job_handle,
                flext_cli.m.Cli.ProcessTreeSignal(
                    signal_number=signal.SIGTERM, force=False
                ),
            ),
        )
        state.process_done.wait(min(0.1, cls._remaining(cleanup_deadline)))
        boundary = cls._process_boundary_empty(process.pid, state.job_handle)
        if boundary.success and not boundary.value:
            cls._append_signal_error(
                state.cleanup_errors,
                cls._signal_process_tree(
                    process,
                    state.job_handle,
                    flext_cli.m.Cli.ProcessTreeSignal(
                        signal_number=signal.SIGKILL, force=True
                    ),
                ),
            )
            # Give the killed child time to exit before probing its boundary;
            # an exited member counts as gone (ADR-039), a live one fails loud.
            state.process_done.wait(min(0.1, cls._remaining(cleanup_deadline)))
        while (
            boundary.success
            and not boundary.value
            and cls._remaining(cleanup_deadline) > 0
        ):
            state.wake.wait(min(0.02, cls._remaining(cleanup_deadline)))
            state.wake.clear()
            boundary = cls._process_boundary_empty(process.pid, state.job_handle)
        if boundary.failure:
            state.cleanup_errors.append(
                boundary.error or "owned process-boundary probe failed",
            )
        elif not boundary.value:
            members = cls._process_boundary_members(process.pid)
            state.cleanup_errors.append(
                "owned process boundary was not empty before return"
                + (f": {members}" if members else ""),
            )

    @staticmethod
    def _append_signal_error(
        errors: MutableSequence[str],
        signal_result: p.Result[bool],
    ) -> None:
        if signal_result.failure:
            errors.append(signal_result.error or "process signal failed")

    @staticmethod
    def _remaining(absolute_deadline: float) -> float:
        return max(0.0, absolute_deadline - time.monotonic())


__all__: list[str] = ["FlextCliUtilitiesRuntimeProcessCleanup"]
