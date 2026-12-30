"""Own service capability contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_cli/_protocols/_services/process
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import threading
from collections.abc import Buffer, Callable, MutableSequence
from typing import Protocol, runtime_checkable


class FlextCliProtocolsServicesProcess:
    """Own service capability contracts.

    Copyright (c) 2026 FLEXT Team. All rights reserved.
    src/flext_cli/_protocols/_services/process
    SPDX-License-Identifier: MIT
    """

    @runtime_checkable
    class RuntimeClosableStream(Protocol):
        """The cleanup capability shared by owned input and output streams."""

        def close(self) -> None:
            """Release the stream."""
            ...

    @runtime_checkable
    class SignalWave(Protocol):
        """Operator-signal forwarding owned by the main thread for worker lifecycles."""

        def subscribe(
            self,
            received_signals: MutableSequence[int],
            wake: threading.Event,
        ) -> Callable[[], None]:
            """Deliver each received signal to one lifecycle until unsubscribed."""
            ...

    @runtime_checkable
    class RuntimeBinaryStream(RuntimeClosableStream, Protocol):
        """Opaque durable sink, retained by identity rather than serialized."""

        def write(self, data: Buffer, /) -> int | None:
            """Write bytes to the sink."""
            ...

        def flush(self) -> None:
            """Flush buffered bytes."""
            ...

        def fileno(self) -> int:
            """Return the underlying descriptor."""
            ...


__all__: list[str] = ["FlextCliProtocolsServicesProcess"]
