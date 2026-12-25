"""Operator-signal broadcast to the process lifecycles of worker threads.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import threading
from functools import partial
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, MutableMapping, MutableSequence


class FlextCliUtilitiesRuntimeSignalWave:
    """One wave of worker-thread lifecycles sharing main-thread signal forwarding.

    The owner installs the operator-signal handlers on the main thread
    and broadcasts each received signal; every worker lifecycle started
    with this wave subscribes its own signal record and wake event, and
    its monitor forwards the signal to the process group it owns.
    """

    def __init__(self) -> None:
        """Start the wave with no subscribed lifecycle."""
        self._lock = threading.Lock()
        self._subscribers: MutableMapping[
            int, tuple[MutableSequence[int], threading.Event]
        ] = {}

    def subscribe(
        self,
        received_signals: MutableSequence[int],
        wake: threading.Event,
    ) -> Callable[[], None]:
        """Deliver each received signal to one lifecycle until unsubscribed.

        Returns:
            The callback that removes the subscription at lifecycle cleanup.

        """
        key = id(received_signals)
        with self._lock:
            self._subscribers[key] = (received_signals, wake)
        return partial(self._unsubscribe, key)

    def broadcast(self, signal_number: int) -> None:
        """Deliver one operator signal to every subscribed lifecycle."""
        with self._lock:
            subscribers = tuple(self._subscribers.values())
        for received_signals, wake in subscribers:
            received_signals.append(signal_number)
            wake.set()

    def _unsubscribe(self, key: int) -> None:
        """Remove one lifecycle from the wave."""
        with self._lock:
            self._subscribers.pop(key, None)


__all__: list[str] = ["FlextCliUtilitiesRuntimeSignalWave"]
