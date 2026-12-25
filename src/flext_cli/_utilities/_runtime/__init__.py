# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Utilities. Runtime package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._utilities._runtime.commands import FlextCliUtilitiesRuntimeCommands
    from flext_cli._utilities._runtime.darwin_process_group import (
        FlextCliUtilitiesRuntimeDarwinProcessGroup,
    )
    from flext_cli._utilities._runtime.managed_process import (
        FlextCliUtilitiesRuntimeManagedProcess,
    )
    from flext_cli._utilities._runtime.managed_start import (
        FlextCliUtilitiesRuntimeManagedStart,
    )
    from flext_cli._utilities._runtime.process_cleanup import (
        FlextCliUtilitiesRuntimeProcessCleanup,
    )
    from flext_cli._utilities._runtime.process_execution import (
        FlextCliUtilitiesRuntimeProcessExecution,
    )
    from flext_cli._utilities._runtime.process_group import (
        FlextCliUtilitiesRuntimeProcessGroup,
    )
    from flext_cli._utilities._runtime.process_isolation import (
        FlextCliUtilitiesRuntimeProcessIsolation,
    )
    from flext_cli._utilities._runtime.process_isolation_inputs import (
        FlextCliUtilitiesRuntimeProcessIsolationInputs,
    )
    from flext_cli._utilities._runtime.process_launch import (
        FlextCliUtilitiesRuntimeProcessLaunch,
    )
    from flext_cli._utilities._runtime.process_monitor import (
        FlextCliUtilitiesRuntimeProcessMonitor,
    )
    from flext_cli._utilities._runtime.process_native_tools import (
        FlextCliUtilitiesRuntimeProcessNativeTools,
    )
    from flext_cli._utilities._runtime.process_outcome import (
        FlextCliUtilitiesRuntimeProcessOutcome,
    )
    from flext_cli._utilities._runtime.process_output import (
        FlextCliUtilitiesRuntimeProcessOutput,
    )
    from flext_cli._utilities._runtime.process_resources import (
        FlextCliUtilitiesRuntimeProcessResources,
    )
    from flext_cli._utilities._runtime.process_start import (
        FlextCliUtilitiesRuntimeProcessStart,
    )
    from flext_cli._utilities._runtime.process_stream import (
        FlextCliUtilitiesRuntimeProcessStream,
    )
    from flext_cli._utilities._runtime.process_threads import (
        FlextCliUtilitiesRuntimeProcessThreads,
    )
    from flext_cli._utilities._runtime.process_timing import (
        FlextCliUtilitiesRuntimeProcessTiming,
    )
    from flext_cli._utilities._runtime.process_wait import (
        FlextCliUtilitiesRuntimeProcessWait,
    )
    from flext_cli._utilities._runtime.signal_wave import (
        FlextCliUtilitiesRuntimeSignalWave,
    )
    from flext_cli._utilities._runtime.windows_job_start import (
        FlextCliUtilitiesRuntimeWindowsJobStart,
    )
    from flext_cli._utilities._runtime.windows_job_state import (
        FlextCliUtilitiesRuntimeWindowsJobState,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliUtilitiesRuntimeCommands": ".commands",
    "FlextCliUtilitiesRuntimeDarwinProcessGroup": ".darwin_process_group",
    "FlextCliUtilitiesRuntimeManagedProcess": ".managed_process",
    "FlextCliUtilitiesRuntimeManagedStart": ".managed_start",
    "FlextCliUtilitiesRuntimeProcessCleanup": ".process_cleanup",
    "FlextCliUtilitiesRuntimeProcessExecution": ".process_execution",
    "FlextCliUtilitiesRuntimeProcessGroup": ".process_group",
    "FlextCliUtilitiesRuntimeProcessIsolation": ".process_isolation",
    "FlextCliUtilitiesRuntimeProcessIsolationInputs": ".process_isolation_inputs",
    "FlextCliUtilitiesRuntimeProcessLaunch": ".process_launch",
    "FlextCliUtilitiesRuntimeProcessMonitor": ".process_monitor",
    "FlextCliUtilitiesRuntimeProcessNativeTools": ".process_native_tools",
    "FlextCliUtilitiesRuntimeProcessOutcome": ".process_outcome",
    "FlextCliUtilitiesRuntimeProcessOutput": ".process_output",
    "FlextCliUtilitiesRuntimeProcessResources": ".process_resources",
    "FlextCliUtilitiesRuntimeProcessStart": ".process_start",
    "FlextCliUtilitiesRuntimeProcessStream": ".process_stream",
    "FlextCliUtilitiesRuntimeProcessThreads": ".process_threads",
    "FlextCliUtilitiesRuntimeProcessTiming": ".process_timing",
    "FlextCliUtilitiesRuntimeProcessWait": ".process_wait",
    "FlextCliUtilitiesRuntimeSignalWave": ".signal_wave",
    "FlextCliUtilitiesRuntimeWindowsJobStart": ".windows_job_start",
    "FlextCliUtilitiesRuntimeWindowsJobState": ".windows_job_state",
}
__all__ = (
    "FlextCliUtilitiesRuntimeCommands",
    "FlextCliUtilitiesRuntimeDarwinProcessGroup",
    "FlextCliUtilitiesRuntimeManagedProcess",
    "FlextCliUtilitiesRuntimeManagedStart",
    "FlextCliUtilitiesRuntimeProcessCleanup",
    "FlextCliUtilitiesRuntimeProcessExecution",
    "FlextCliUtilitiesRuntimeProcessGroup",
    "FlextCliUtilitiesRuntimeProcessIsolation",
    "FlextCliUtilitiesRuntimeProcessIsolationInputs",
    "FlextCliUtilitiesRuntimeProcessLaunch",
    "FlextCliUtilitiesRuntimeProcessMonitor",
    "FlextCliUtilitiesRuntimeProcessNativeTools",
    "FlextCliUtilitiesRuntimeProcessOutcome",
    "FlextCliUtilitiesRuntimeProcessOutput",
    "FlextCliUtilitiesRuntimeProcessResources",
    "FlextCliUtilitiesRuntimeProcessStart",
    "FlextCliUtilitiesRuntimeProcessStream",
    "FlextCliUtilitiesRuntimeProcessThreads",
    "FlextCliUtilitiesRuntimeProcessTiming",
    "FlextCliUtilitiesRuntimeProcessWait",
    "FlextCliUtilitiesRuntimeSignalWave",
    "FlextCliUtilitiesRuntimeWindowsJobStart",
    "FlextCliUtilitiesRuntimeWindowsJobState",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
