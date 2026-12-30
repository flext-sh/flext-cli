"""Native process lifecycle for the FLEXT CLI.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import gc
import signal
from typing import TYPE_CHECKING

from flext_cli import c
from flext_cli._utilities._runtime import FlextCliUtilitiesRuntimeProcessCleanup

if TYPE_CHECKING:
    from collections.abc import Callable
    from types import FrameType
    from typing import Never


class FlextCliUtilitiesRuntimeProcessEntry:
    """Own signal handling and interpreter setup for a CLI process."""

    @classmethod
    def process_main(cls, entry: Callable[[], int]) -> Never:
        """Run one process entry with signals, collection pace and finalization.

        Raises:
            SystemExit: With the entry status or the forwarded signal status.

        """

        def stop(signum: int, _frame: FrameType | None) -> Never:
            raise SystemExit(c.Cli.SIGNAL_EXIT_OFFSET + signum)

        forwarded = FlextCliUtilitiesRuntimeProcessCleanup.process_forwarded_signals()
        for stopped in forwarded:
            signal.signal(stopped, stop)
        gc.set_threshold(*c.Cli.PROCESS_GC_THRESHOLD)
        code = entry()
        gc.freeze()
        raise SystemExit(code)


__all__: list[str] = ["FlextCliUtilitiesRuntimeProcessEntry"]
