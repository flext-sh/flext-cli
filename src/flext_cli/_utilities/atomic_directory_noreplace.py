"""Platform owner for descriptor-bound, no-clobber directory rename.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import ClassVar


class FlextCliUtilitiesAtomicDirectoryNoreplace:
    """Canonical namespace owner."""

    _RENAME_NOREPLACE: ClassVar[int] = 1

    _RENAME_EXCL: ClassVar[int] = 4


__all__: list[str] = ["FlextCliUtilitiesAtomicDirectoryNoreplace"]
