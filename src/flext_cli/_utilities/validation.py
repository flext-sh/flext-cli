"""CLI validation helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence
from typing import TYPE_CHECKING

from flext_cli import c, r

if TYPE_CHECKING:
    from flext_cli import p


class FlextCliUtilitiesValidation:
    """Validation methods exposed directly on ``u.Cli``."""

    @staticmethod
    def validate_format(format_type: str) -> p.Result[str]:
        """Validate one CLI output format.

        Returns:
            The resulting ``p.Result[str]``.

        """
        fmt = format_type.lower()

        if fmt not in set(c.Cli.OUTPUT_FORMATS):
            return r[str].fail(
                c.Cli.ERR_INVALID_OUTPUT_FORMAT.format(format=format_type),
            )
        return r[str].ok(fmt)


__all__: MutableSequence[str] = ["FlextCliUtilitiesValidation"]
