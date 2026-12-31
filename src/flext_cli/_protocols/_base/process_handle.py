"""FlextCli protocol definitions - Structural typing contracts.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from flext_core import p

from flext_cli._protocols._base import FlextCliProtocolsBaseCliSettings


class FlextCliProtocolsBaseProcessHandle(FlextCliProtocolsBaseCliSettings):
    """Declares the process handle contract."""

    @runtime_checkable
    class Settings(
        p.LoggingSettings,
        FlextCliProtocolsBaseCliSettings.CliSettings,
        Protocol,
    ):
        """Protocol for CLI runtime settings consumed by the public services.

        NOTE (multi-agent): settings are flat ``cli_*`` scalars (§2.6); the
        nested ``Cli`` branch and its pyrefly ``Final`` workaround were
        removed with it. The flat field contract comes from
        ``CliSettings`` in ``cli_settings.py`` via protocol composition.
        """

        @classmethod
        def reset_for_testing(cls) -> None:
            """Reset the process-wide singleton (test isolation only)."""
            ...

    # mro-zf1s: binary command consumers type against p, never the model owner.


__all__: list[str] = ["FlextCliProtocolsBaseProcessHandle"]
