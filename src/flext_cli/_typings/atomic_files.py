"""Physical filesystem identities of the atomic file operations.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path


class FlextCliTypesAtomicFiles:
    """Types of the states and native calls behind atomic file replacement."""

    type PhysicalState = tuple[int, int, int, int | None, int | None]
    type DirectoryPhysicalState = tuple[int, int, int, int, int | None, int | None]
    type RenameAt2 = Callable[[int, bytes, int, bytes, int], int]
    type DirectoryChainInspection = tuple[
        Path,
        os.stat_result,
        tuple[tuple[int, int], ...],
        tuple[Path, ...],
    ]


__all__: list[str] = ["FlextCliTypesAtomicFiles"]
