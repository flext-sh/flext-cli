# AUTO-GENERATED FILE — Regenerate with: make check
"""Own service capability contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_protocols/_services/_base/process_handle
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import IO, Protocol, runtime_checkable


class FlextCliProtocolsServicesBaseProcessHandle:
    """Own service capability contracts.

    Copyright (c) 2026 FLEXT Team. All rights reserved.
    src/flext_cli/_protocols/_services/_base/process_handle
    SPDX-License-Identifier: MIT
    """

    @runtime_checkable
    class ProcessHandle(Protocol):
        """Raw child handle owned by the single spawn engine.

        The engine owner returns exactly one native child through this
        contract; portable lifecycle utilities and the managed facade each
        consume the declared members they need and adapt their public
        contracts at their own boundaries.
        """

        @property
        def pid(self) -> int:
            """Operating-system process identifier."""
            ...

        @property
        def stdout(self) -> IO[bytes] | None:
            """Binary standard-output pipe when requested."""
            ...

        @property
        def stderr(self) -> IO[bytes] | None:
            """Binary standard-error pipe when requested separately."""
            ...

        @property
        def stdin(self) -> IO[bytes] | None:
            """Binary standard-input pipe when requested."""
            ...

        def communicate(
            self,
            input_data: bytes | None = None,
            /,
            timeout: float | None = None,
        ) -> tuple[bytes | None, bytes | None]:
            """Send binary input and drain pipes; inherited streams return None."""
            ...

        def kill(self) -> None:
            """Force termination of the root process."""
            ...

        def poll(self) -> int | None:
            """Return the root exit code when available."""
            ...

        def send_signal(self, sig: int) -> None:
            """Send one platform signal to the root process."""
            ...

        def wait(self) -> int:
            """Block until the root process is reaped and return its exit code."""
            ...


__all__: list[str] = ["FlextCliProtocolsServicesBaseProcessHandle"]
