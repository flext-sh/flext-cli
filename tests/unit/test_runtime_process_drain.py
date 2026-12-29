"""A reaped child's output drain never turns its exit status into a failure.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import signal
import sys
import threading
import time
from collections.abc import MutableSequence
from io import StringIO
from typing import TYPE_CHECKING

import pytest
from flext_infra import FlextInfraTestRunner

from tests import c, m, p, tm, u

if TYPE_CHECKING:
    from typing import ClassVar


pytestmark = [FlextInfraTestRunner.nodes.mark.slow]


class TestsFlextCliRuntimeProcessDrain:
    """Prove the drain is bounded and reports an escaped pipe holder."""

    HOLD_SECONDS: ClassVar[int] = 8

    ESCAPING_PARENT: ClassVar[str] = (
        "import subprocess,sys;"
        "holder=subprocess.Popen("
        f"[sys.executable,'-I','-S','-c','import time;time.sleep({HOLD_SECONDS})'],"
        "start_new_session=True);"
        "print(holder.pid,flush=True)"
    )

    STDOUT_ONLY_PARENT: ClassVar[str] = ESCAPING_PARENT.replace(
        "start_new_session=True", "start_new_session=True,stderr=subprocess.DEVNULL"
    )

    @staticmethod
    def _observe_logging(records: MutableSequence[p.LoggingRecord]) -> None:
        u.configure_structlog(
            settings=m.StructlogOptions(
                async_logging=False,
                handlers=(u.create_logging_handler(stream=StringIO()),),
                observers=(records.append,),
            ),
            runtime_settings=u.resolve_logging_settings(
                log_level=c.LogLevel.DEBUG, debug=False, trace=False
            ),
        )

    @pytest.mark.usefixtures("preserve_logging")
    def test_pipe_held_by_an_escaped_descendant_keeps_the_success(self) -> None:
        """A child that exits 0 stays a success while a descendant holds its pipe.

        The holder leaves the owned process group, inherits stdout and
        outlives the drain grace. The exit status and the captured bytes are
        kept, the run returns within the grace, and the holder is reported as
        one WARNING carrying its pid.
        """
        records: MutableSequence[p.LoggingRecord] = []
        self._observe_logging(records)
        threads_before = threading.active_count()
        started = time.monotonic()

        result = u.Cli.run([
            sys.executable,
            "-I",
            "-S",
            "-c",
            self.ESCAPING_PARENT,
        ])

        elapsed = time.monotonic() - started
        holder = int(tm.ok(result).stdout.strip())
        try:
            tm.that(tm.ok(result).outcome.raw_return_code, eq=0)
            tm.that(elapsed, lt=self.HOLD_SECONDS - 1)
            tm.that(threading.active_count() - threads_before, lte=0)
            warnings = [
                record
                for record in records
                if record.level == c.LogLevel.WARNING.lower()
                and "held open by a descendant" in record.message
            ]
            tm.that(len(warnings), eq=1)
            tm.that(warnings[0].context["holder_pids"], eq=[holder])
            streams = str(warnings[0].context["streams"])
            tm.that(streams, has="flext-cli-process-stderr")
            tm.that(streams, has="flext-cli-process-stdout")
        finally:
            os.kill(holder, signal.SIGKILL)

    @pytest.mark.usefixtures("preserve_logging")
    def test_only_the_held_stream_is_reported_in_one_warning(self) -> None:
        """Separate pipes: a holder of stdout alone names stdout alone, once."""
        records: MutableSequence[p.LoggingRecord] = []
        self._observe_logging(records)

        result = u.Cli.run([
            sys.executable,
            "-I",
            "-S",
            "-c",
            self.STDOUT_ONLY_PARENT,
        ])

        holder = int(tm.ok(result).stdout.strip())
        try:
            warnings = [r for r in records if "held open by a descendant" in r.message]
            tm.that(len(warnings), eq=1)
            tm.that(warnings[0].context["streams"], eq=["flext-cli-process-stdout"])
            tm.that(warnings[0].context["holder_pids"], eq=[holder])
        finally:
            os.kill(holder, signal.SIGKILL)

    @pytest.mark.usefixtures("preserve_logging")
    def test_pipe_held_by_an_escaped_descendant_under_a_timeout(self) -> None:
        """A timeout larger than the holder's life does not delay the drain either."""
        records: MutableSequence[p.LoggingRecord] = []
        self._observe_logging(records)
        started = time.monotonic()

        result = u.Cli.run(
            [sys.executable, "-I", "-S", "-c", self.ESCAPING_PARENT],
            m.Cli.RunRequest(timeout=self.HOLD_SECONDS * 4),
        )

        elapsed = time.monotonic() - started
        holder = int(tm.ok(result).stdout.strip())
        try:
            tm.that(elapsed, lt=self.HOLD_SECONDS - 1)
            tm.that(
                len([r for r in records if "held open by a descendant" in r.message]),
                eq=1,
            )
        finally:
            os.kill(holder, signal.SIGKILL)

    @staticmethod
    def test_child_still_running_past_its_timeout_times_out() -> None:
        """A genuinely running child keeps the timeout semantics."""
        result = u.Cli.run(
            [sys.executable, "-I", "-S", "-c", "import time;time.sleep(30)"],
            m.Cli.RunRequest(timeout=1),
        )

        tm.fail(result)
        data = tm.not_none(result.error_data)
        tm.that(data[c.Cli.PROCESS_TIMED_OUT_KEY], eq=True)
