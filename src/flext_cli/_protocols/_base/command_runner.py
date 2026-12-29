"""FlextCli protocol definitions - Structural typing contracts.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_cli._protocols._base import FlextCliProtocolsBaseProcessHandle

if TYPE_CHECKING:
    from collections.abc import Sequence


if TYPE_CHECKING:
    from flext_cli._protocols._base import FlextCliProtocolsBaseCommandExecution

if TYPE_CHECKING:
    from flext_core import p

    from flext_cli._protocols import FlextCliProtocolsProcess


class FlextCliProtocolsBaseCommandRunner(FlextCliProtocolsBaseProcessHandle):
    """Declares the command runner contract."""

    @runtime_checkable
    class CommandRunner(Protocol):
        """Contract for generic command execution services."""

        def run(
            self,
            cmd: Sequence[str],
            request: FlextCliProtocolsProcess.RunRequest | None = None,
        ) -> p.Result[FlextCliProtocolsBaseCommandExecution.CommandOutput]:
            """Execute one child process as the request declares."""
            ...


__all__: list[str] = ["FlextCliProtocolsBaseCommandRunner"]
