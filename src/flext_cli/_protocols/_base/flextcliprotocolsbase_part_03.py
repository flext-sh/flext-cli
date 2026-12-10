"""FlextCli protocol definitions - Structural typing contracts.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Literal, Protocol, overload, runtime_checkable

from flext_cli._protocols._base import FlextCliProtocolsBasePart02

if TYPE_CHECKING:
    from flext_cli._protocols._base import FlextCliProtocolsBaseFlextclimodelsbasePart01

if TYPE_CHECKING:
    from flext_core import p

    from flext_cli import t
    from flext_cli._protocols import FlextCliProtocolsProcess


class FlextCliProtocolsBasePart03(FlextCliProtocolsBasePart02):
    """Implementation part for FlextCliProtocolsBasePart03."""

    @runtime_checkable
    class CommandRunner(Protocol):
        """Contract for generic command execution: one verb, every behavior a parameter.

        ``check`` requires a zero exit; ``capture`` keeps the standard streams
        in memory (``False`` inherits them live); ``output_file`` spools the
        exact bytes to disk; ``returns`` picks the payload the caller reads.
        """

        @overload
        def run(
            self,
            cmd: Sequence[str],
            cwd: t.Cli.TextPath | None = None,
            timeout: int | None = None,
            *,
            options: FlextCliProtocolsProcess.ProcessOptions | None = None,
            capture: bool = True,
            check: bool = True,
            output_file: t.Cli.TextPath,
            start_new_session: bool = False,
            returns: Literal["output"] = "output",
        ) -> p.Result[FlextCliProtocolsBaseFlextclimodelsbasePart01.ProcessOutcome]: ...

        @overload
        def run(
            self,
            cmd: Sequence[str],
            cwd: t.Cli.TextPath | None = None,
            timeout: int | None = None,
            *,
            options: FlextCliProtocolsProcess.ProcessOptions | None = None,
            capture: bool = True,
            check: bool = True,
            output_file: None = None,
            start_new_session: bool = False,
            returns: Literal["output"] = "output",
        ) -> p.Result[FlextCliProtocolsBaseFlextclimodelsbasePart01.CommandOutput]: ...

        @overload
        def run(
            self,
            cmd: Sequence[str],
            cwd: t.Cli.TextPath | None = None,
            timeout: int | None = None,
            *,
            options: FlextCliProtocolsProcess.ProcessOptions | None = None,
            capture: bool = True,
            check: bool = True,
            output_file: None = None,
            start_new_session: bool = False,
            returns: Literal["bytes"],
        ) -> p.Result[
            FlextCliProtocolsBaseFlextclimodelsbasePart01.CommandBytesOutput
        ]: ...

        @overload
        def run(
            self,
            cmd: Sequence[str],
            cwd: t.Cli.TextPath | None = None,
            timeout: int | None = None,
            *,
            options: FlextCliProtocolsProcess.ProcessOptions | None = None,
            capture: bool = True,
            check: bool = True,
            output_file: None = None,
            start_new_session: bool = False,
            returns: Literal["process"],
        ) -> p.Result[FlextCliProtocolsProcess.ManagedProcess]: ...

        @overload
        def run(
            self,
            cmd: Sequence[str],
            cwd: t.Cli.TextPath | None = None,
            timeout: int | None = None,
            *,
            options: FlextCliProtocolsProcess.ProcessOptions | None = None,
            capture: bool = True,
            check: bool = True,
            output_file: None = None,
            start_new_session: bool = False,
            returns: Literal["ok"],
        ) -> p.Result[bool]: ...

        @overload
        def run(
            self,
            cmd: Sequence[str],
            cwd: t.Cli.TextPath | None = None,
            timeout: int | None = None,
            *,
            options: FlextCliProtocolsProcess.ProcessOptions | None = None,
            capture: bool = True,
            check: bool = True,
            output_file: None = None,
            start_new_session: bool = False,
            returns: Literal["stdout"],
        ) -> p.Result[str]: ...


__all__: list[str] = ["FlextCliProtocolsBasePart03"]
