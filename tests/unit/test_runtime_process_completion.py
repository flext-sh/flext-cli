"""Real child completion ends monitoring before the execution deadline.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import gc
import os
import signal
import sys
import threading
import time
import traceback
from pathlib import Path
from typing import TYPE_CHECKING

import flext_infra
import pytest

import tests
from tests import c

if TYPE_CHECKING:
    from types import FrameType


pytestmark = [flext_infra.FlextInfraTestRunner.nodes.mark.slow]


class TestsFlextCliRuntimeProcessCompletion:
    """A completed child must not wait for its execution deadline."""

    @staticmethod
    def test_completion_before_wake_clear_ends_monitoring(tmp_path: Path) -> None:
        """A child that completes is reported complete, never timed out.

        A monitor that lost the completion notification would sleep until its
        deadline and report ``timed_out``; the public outcome, not the host
        clock or private scheduling state, proves that it did not.
        """
        result = (
            tests.u
            .Cli()
            .run(
                [sys.executable, "-I", "-S", "-c", "print('complete')"],
                tests.m.Cli.RunRequest(
                    timeout=4,
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=tmp_path / "completion.log",
                ),
            )
            .map(lambda output: output.outcome)
        )

        outcome = tests.tm.ok(result)
        tests.tm.that(outcome.raw_return_code, eq=0)
        tests.tm.fail(outcome.timed_out)
        tests.tm.that((tmp_path / "completion.log").read_text(), eq="complete\n")

    @staticmethod
    def _cancelled_process_ids(process_info: Path) -> tuple[int, int, int]:
        """Read the fixture PIDs and reclaim its group if cancellation left it alive.

        Returns:
            The fixture root PID, process group and descendant PID.

        """
        root_pid, group, child_pid = map(
            int, process_info.read_text(encoding="utf-8").split()
        )
        tests.tm.that(root_pid, eq=group)
        tests.tm.that(group, ne=os.getpgrp())
        try:
            os.killpg(group, 0)
        except ProcessLookupError:
            pass
        else:
            os.killpg(group, signal.SIGTERM)
            os.waitpid(root_pid, 0)
            pytest.fail("owned process boundary survived cancellation")
        return root_pid, group, child_pid

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.skipif(
        os.name == "nt", reason="Requires native POSIX user signals"
    )
    @pytest.mark.parametrize("durable", [False, True])
    @pytest.mark.parametrize("before_waiter", [False, True])
    def test_cancellation_reaps_owned_children_and_preserves_cleanup_notes(
        tmp_path: Path, *, durable: bool, before_waiter: bool
    ) -> None:
        """A real cancellation escapes unchanged after closing its owned boundary."""
        process_info = tmp_path / "cancelled-processes"
        attachment_gate = tmp_path / "attachment-gate"
        if before_waiter:
            os.mkfifo(attachment_gate)
        child = "import os,signal;print(os.getpid(),flush=True);signal.pause()"
        parent = (
            "import os,pathlib,signal,subprocess,sys\n"
            "def stop(*_): raise SystemExit(0)\n"
            "signal.signal(signal.SIGTERM,stop)\n"
            "with subprocess.Popen([sys.executable,'-I','-S','-c',sys.argv[2]],"
            "stdout=subprocess.PIPE) as child:\n"
            " pid=child.stdout.readline().decode().strip()\n"
            " pathlib.Path(sys.argv[1]).write_text("
            "f'{os.getpid()} {os.getpgrp()} {pid}')\n"
            " if sys.argv[3]:\n"
            "  with open(sys.argv[3],'rb',buffering=0) as gate: gate.read(1)\n"
            " os.kill(os.getppid(),signal.SIGUSR1)\n"
            " try: signal.pause()\n"
            " finally: child.wait()\n"
        )
        command = (
            sys.executable,
            "-I",
            "-S",
            "-c",
            parent,
            str(process_info),
            child,
            str(attachment_gate) if before_waiter else "",
        )
        interrupted = pytest.fail.Exception("original process cancellation")
        interrupted.add_note("original caller note")
        cause = RuntimeError("original caller boundary")

        def interrupt(_signal: int, _frame: FrameType | None) -> None:
            raise interrupted from cause

        def release_child[T](frame: FrameType, event: str, _argument: T) -> None:
            if event == "call" and frame.f_code.co_name == "_attach_process_streams":
                with attachment_gate.open("wb", buffering=0) as gate:
                    gate.write(b"1")
                # Why: signal.pause() loses a SIGUSR1 that arrives between the
                # last signal check and the syscall, and then waits for the
                # test timeout; a short sleep loop runs the handler promptly.
                while True:
                    time.sleep(0.01)

        handlers = tuple(
            signal.getsignal(number)
            for number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
        )
        threads = tuple(threading.enumerate())
        previous = signal.signal(signal.SIGUSR1, interrupt)
        previous_profile = sys.getprofile()
        try:
            if before_waiter:
                sys.setprofile(release_child)
            with flext_infra.FlextInfraTestRunner.nodes.raises(
                pytest.fail.Exception, match="original process"
            ) as raised:
                tests.u.Cli.run(
                    command,
                    tests.m.Cli.RunRequest(
                        check=False,
                        output=c.Cli.ProcessOutputMode.FILE,
                        output_file=os.devnull,
                    ),
                ).map(lambda output: output.outcome) if durable else tests.u.Cli.run(
                    command,
                    tests.m.Cli.RunRequest(
                        check=False, output=c.Cli.ProcessOutputMode.BYTES
                    ),
                )
        finally:
            sys.setprofile(previous_profile)
            signal.signal(signal.SIGUSR1, previous)

        root_pid, group, child_pid = (
            TestsFlextCliRuntimeProcessCompletion._cancelled_process_ids(process_info)
        )

        tests.tm.that(raised.value is interrupted, eq=True)
        tests.tm.that(raised.value.__cause__ is cause, eq=True)
        tests.tm.that(
            traceback.extract_tb(raised.value.__traceback__)[-1].name, eq="interrupt"
        )
        tests.tm.that(raised.value.__notes__[0], eq="original caller note")
        if durable:
            tests.tm.that(
                any(
                    "durable log flush error" in note for note in raised.value.__notes__
                ),
                eq=True,
            )
        else:
            tests.tm.that(raised.value.__notes__, eq=["original caller note"])
        for pid in (root_pid, child_pid):
            with flext_infra.FlextInfraTestRunner.nodes.raises(ProcessLookupError):
                os.kill(pid, 0)
        with flext_infra.FlextInfraTestRunner.nodes.raises(ProcessLookupError):
            os.killpg(group, 0)
        tests.tm.that(tuple(threading.enumerate()), eq=threads)
        tests.tm.that(
            tuple(
                signal.getsignal(number)
                for number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
            ),
            eq=handlers,
        )
        gc.collect()

    @staticmethod
    @pytest.mark.parametrize(
        "interrupted",
        [
            KeyboardInterrupt(),
            SystemExit(47),
            pytest.fail.Exception("cleanup cancelled"),
        ],
    )
    def test_cleanup_interruption_escapes_after_operational_failure(
        tmp_path: Path,
        interrupted: BaseException,
    ) -> None:
        """A fresh interruption during cleanup must not become an ordinary result."""
        handlers = tuple(
            signal.getsignal(number)
            for number in tests.u.Cli.process_forwarded_signals()
        )

        def interrupt_cleanup[T](frame: FrameType, event: str, _argument: T) -> None:
            if (
                event == "return"
                and frame.f_code.co_name == "_restore_forwarding_handlers"
            ):
                raise interrupted

        previous_profile = sys.getprofile()
        try:
            sys.setprofile(interrupt_cleanup)
            with flext_infra.FlextInfraTestRunner.nodes.raises(
                type(interrupted)
            ) as raised:
                tests.u.Cli.run(
                    [sys.executable, "-I", "-S", "-c", "pass"],
                    tests.m.Cli.RunRequest(
                        check=False,
                        output=c.Cli.ProcessOutputMode.FILE,
                        output_file=tmp_path,
                    ),
                ).map(lambda output: output.outcome)
        finally:
            sys.setprofile(previous_profile)

        tests.tm.that(raised.value is interrupted, eq=True)
        tests.tm.that(
            tuple(
                signal.getsignal(number)
                for number in tests.u.Cli.process_forwarded_signals()
            ),
            eq=handlers,
        )

    @staticmethod
    def test_a_child_pipe_above_the_select_limit_is_still_pumped() -> None:
        """Descriptors past FD_SETSIZE are waited on with poll, not select.

        Why: the deploy holds one pinned parent descriptor per accepted
        artifact, so its child pipes land above 1024; select() refuses those
        and the child's output was lost with a ValueError.
        """
        held = [os.open(os.devnull, os.O_RDONLY) for _ in range(1100)]
        try:
            result = tests.u.Cli.run(
                [sys.executable, "-I", "-S", "-c", "print('beyond-select')"],
                tests.m.Cli.RunRequest(timeout=10),
            )
        finally:
            for descriptor in held:
                os.close(descriptor)
        output = tests.tm.ok(result)
        tests.tm.that(output.stdout.strip(), eq="beyond-select")
