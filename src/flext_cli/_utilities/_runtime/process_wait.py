"""Blocking root-process reaping isolated from lifecycle coordination.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import flext_cli

if TYPE_CHECKING:
    from flext_cli import p


class FlextCliUtilitiesRuntimeProcessWait:
    """Reap a root process once and wake event-driven lifecycle monitoring."""

    @staticmethod
    def _wait_for_root_process(
        process: p.Cli.ProcessHandle,
        state: p.Cli.RuntimeProcessState,
    ) -> None:
        try:
            state.return_codes.append(process.wait())
        except flext_cli.c.EXC_OS_VALUE as exc:
            state.failures.append(f"root process wait error: {exc}")
        finally:
            state.process_done.set()
            state.wake.set()


__all__: list[str] = ["FlextCliUtilitiesRuntimeProcessWait"]
