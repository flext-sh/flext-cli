"""CLI command-service helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence
from typing import TYPE_CHECKING

from flext_core import u

import flext_cli

if TYPE_CHECKING:
    from flext_cli import p


class FlextCliUtilitiesCmd:
    """Utility helpers for the CLI runtime status shared by every service."""

    @staticmethod
    def cmd_status() -> p.Cli.RuntimeStatus:
        """Return the canonical public CLI runtime status model.

        Returns:
            The canonical public CLI runtime status model.

        """
        return flext_cli.m.Cli.RuntimeStatus(
            status=flext_cli.c.Cli.ServiceStatus.OPERATIONAL,
            service=flext_cli.c.Cli.FLEXT_CLI,
            timestamp=u.generate("timestamp"),
            version=flext_cli.c.Cli.CLI_VERSION,
            components=flext_cli.m.Cli.RuntimeComponents(
                settings="available",
                formatters="available",
                prompts="available",
                rules="available",
            ),
        )


__all__: MutableSequence[str] = ["FlextCliUtilitiesCmd"]
