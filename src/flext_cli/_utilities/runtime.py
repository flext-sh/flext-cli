# AUTO-GENERATED FILE — Regenerate with: make check
"""Compose CLI process operations.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessEntry

if TYPE_CHECKING:
    import signal
    from collections.abc import Callable, Mapping, Sequence
    from contextlib import AbstractContextManager
    from typing import BinaryIO

    from flext_cli import p


class _FlextCliUtilitiesRuntimeCommands:
    """Calls to ``FlextCliUtilitiesRuntimeCommands``."""

    @staticmethod
    def child_communicate(
        process: p.Cli.ProcessHandle,
        *,
        timeout: float | None,
    ) -> p.Result[tuple[bytes, bytes]]:
        """Drain process pipes through the declared timeout result boundary.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeCommands

        part = FlextCliUtilitiesRuntimeCommands
        return part.child_communicate(process, timeout=timeout)

    @staticmethod
    def process_env(
        *,
        overrides: Mapping[str, str] | None = None,
        remove_keys: Sequence[str] = (),
    ) -> dict[str, str]:
        """Resolve inherited process inputs through the environment model.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeCommands

        part = FlextCliUtilitiesRuntimeCommands
        return part.process_env(overrides=overrides, remove_keys=remove_keys)

    @staticmethod
    def resolved_process_env(
        env: Mapping[str, str] | None,
        remove_env_keys: Sequence[str] = (),
        *,
        inherit_environment: bool = True,
    ) -> dict[str, str] | None:
        """Apply overlays and explicit removals without borrowing environments.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeCommands

        part = FlextCliUtilitiesRuntimeCommands
        return part.resolved_process_env(
            env, remove_env_keys, inherit_environment=inherit_environment
        )

    @staticmethod
    def run(
        cmd: Sequence[str],
        request: p.Cli.RunRequest | None = None,
    ) -> p.Result[p.Cli.CommandOutput]:
        """Shape one validated request around the unchanged streamed engine.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeCommands

        part = FlextCliUtilitiesRuntimeCommands
        return part.run(cmd, request)

    @staticmethod
    def spawn_runtime_process(
        command: p.Cli.RuntimeSpawnCommand,
        stdin_handle: BinaryIO | None,
        *,
        options: p.Cli.RuntimeSpawnOptions,
    ) -> p.Cli.ProcessHandle:
        """Delegate child creation to the single native process engine.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeCommands

        part = FlextCliUtilitiesRuntimeCommands
        return part.spawn_runtime_process(command, stdin_handle, options=options)


class _FlextCliUtilitiesRuntimeProcessCleanup:
    """Calls to ``FlextCliUtilitiesRuntimeProcessCleanup``."""

    @staticmethod
    def process_deadline_expire() -> None:
        """End the active process deadline scope now, through the same handler."""
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessCleanup

        part = FlextCliUtilitiesRuntimeProcessCleanup
        part.process_deadline_expire()

    @staticmethod
    def process_deadline_scope(
        deadline: p.Cli.ProcessDeadline | None,
    ) -> AbstractContextManager[None]:
        """Bound the calling process by one absolute deadline.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessCleanup

        part = FlextCliUtilitiesRuntimeProcessCleanup
        return part.process_deadline_scope(deadline)

    @staticmethod
    def process_forwarded_signals() -> tuple[signal.Signals, ...]:
        """Select the operator signals supported by the native process supervisor.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessCleanup

        part = FlextCliUtilitiesRuntimeProcessCleanup
        return part.process_forwarded_signals()

    @staticmethod
    def process_signal_wave() -> AbstractContextManager[p.Cli.SignalWave]:
        """Own operator-signal forwarding for lifecycles run in worker threads.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessCleanup

        part = FlextCliUtilitiesRuntimeProcessCleanup
        return part.process_signal_wave()

    @staticmethod
    def run_in_signal_wave[T](
        tasks: Sequence[Callable[[p.Cli.SignalWave], T]],
        *,
        max_workers: int,
        signal_wave: p.Cli.SignalWave | None = None,
    ) -> tuple[T, ...]:
        """Run independent tasks concurrently, each receiving its signal wave.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessCleanup

        part = FlextCliUtilitiesRuntimeProcessCleanup
        return part.run_in_signal_wave(
            tasks, max_workers=max_workers, signal_wave=signal_wave
        )


class _FlextCliUtilitiesRuntimeProcessGroup:
    """Calls to ``FlextCliUtilitiesRuntimeProcessGroup``."""

    @staticmethod
    def signal_process_tree(
        process: p.Cli.ProcessHandle,
        job_handle: int,
        tree_signal: p.Cli.ProcessTreeSignal,
    ) -> p.Result[bool]:
        """Signal the complete owned process tree.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessGroup

        part = FlextCliUtilitiesRuntimeProcessGroup
        return part.signal_process_tree(process, job_handle, tree_signal)


class _FlextCliUtilitiesRuntimeProcessNativeTools:
    """Calls to ``FlextCliUtilitiesRuntimeProcessNativeTools``."""

    @staticmethod
    def native_binary_identity(
        content: bytes, *, require_static: bool
    ) -> tuple[int, int, int]:
        """Read the immutable ELF ABI and reject dynamic native compiler loading.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import (
            FlextCliUtilitiesRuntimeProcessNativeTools,
        )

        part = FlextCliUtilitiesRuntimeProcessNativeTools
        return part.native_binary_identity(content, require_static=require_static)

    @staticmethod
    def native_process_policy_arguments(*, fixture: bool = False) -> tuple[str, ...]:
        """Return the source-owned symbolic native denial obligations.

        The part documents the rest.

        """
        from flext_cli._utilities._runtime import (
            FlextCliUtilitiesRuntimeProcessNativeTools,
        )

        part = FlextCliUtilitiesRuntimeProcessNativeTools
        return part.native_process_policy_arguments(fixture=fixture)

    @staticmethod
    def native_process_policy_identity(*, fixture: bool = False) -> str:
        """Fingerprint the exact NUL-terminated native policy argument vector.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import (
            FlextCliUtilitiesRuntimeProcessNativeTools,
        )

        part = FlextCliUtilitiesRuntimeProcessNativeTools
        return part.native_process_policy_identity(fixture=fixture)

    @staticmethod
    def native_process_policy_observations(*, fixture: bool = False) -> dict[str, int]:
        """Select the required real bootstrap observations for the policy.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._runtime import (
            FlextCliUtilitiesRuntimeProcessNativeTools,
        )

        part = FlextCliUtilitiesRuntimeProcessNativeTools
        return part.native_process_policy_observations(fixture=fixture)


class _FlextCliUtilitiesRuntimeProcessOutcome:
    """Calls to ``FlextCliUtilitiesRuntimeProcessOutcome``."""

    @staticmethod
    def process_raise_if_interrupted[T](result: p.Result[T]) -> None:
        """Propagate an operator signal proven by a completed command result.

        The part documents the rest.

        """
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessOutcome

        part = FlextCliUtilitiesRuntimeProcessOutcome
        part.process_raise_if_interrupted(result)

    @staticmethod
    def process_succeeded(outcome: p.Cli.ProcessOutcome) -> bool:
        """Return whether every causal completion field describes success.

        The part documents the rest.

        """
        from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessOutcome

        part = FlextCliUtilitiesRuntimeProcessOutcome
        return part.process_succeeded(outcome)


class _FlextCliUtilitiesRuntimeWindowsJobState:
    """Calls to ``FlextCliUtilitiesRuntimeWindowsJobState``."""

    @staticmethod
    def windows_job_active_count(job_handle: int) -> p.Result[int]:
        """Return active members of one owned Windows Job Object.

        The part documents the rest.

        """
        from flext_cli._utilities._runtime import (
            FlextCliUtilitiesRuntimeWindowsJobState,
        )

        part = FlextCliUtilitiesRuntimeWindowsJobState
        return part.windows_job_active_count(job_handle)


class FlextCliUtilitiesRuntime(
    _FlextCliUtilitiesRuntimeCommands,
    _FlextCliUtilitiesRuntimeProcessCleanup,
    _FlextCliUtilitiesRuntimeProcessGroup,
    _FlextCliUtilitiesRuntimeProcessNativeTools,
    _FlextCliUtilitiesRuntimeProcessOutcome,
    _FlextCliUtilitiesRuntimeWindowsJobState,
    FlextCliUtilitiesRuntimeProcessEntry,
):
    """Expose typed process execution through its owner."""


__all__: list[str] = ["FlextCliUtilitiesRuntime"]
