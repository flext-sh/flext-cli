"""Signal, deadline, and descendant containment contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import ctypes
import os
import signal
import sys
import threading
import time
from collections import UserList
from collections.abc import Generator, Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING, override

import flext_infra
import pytest

import tests
from tests import c, p

if TYPE_CHECKING:
    from collections.abc import Callable


if TYPE_CHECKING:
    from pathlib import Path


pytestmark = [flext_infra.FlextInfraTestRunner.nodes.mark.slow]


def _deadline(*, seconds: float, grace: float) -> p.Cli.ProcessDeadline:
    return tests.m.Cli.ProcessDeadline(
        expires_at_monotonic=time.monotonic() + seconds,
        termination_grace_seconds=grace,
    )


@contextmanager
def _unreaped_orphans() -> Generator[bool]:
    """Adopt orphaned descendants without reaping them, where the kernel allows.

    Linux ``prctl(2)`` makes this process the child subreaper, so a killed
    orphan of the owned group stays a zombie member until the test reaps it.
    Other platforms hand orphans to their own reaper and yield ``False``.

    Yields:
        Whether this process retains its orphaned descendants unreaped.

    """
    if sys.platform != "linux":
        yield False
        return
    set_child_subreaper, get_child_subreaper = 36, 37
    prctl = ctypes.CDLL(None, use_errno=True).prctl
    previous = ctypes.c_int(0)
    tests.tm.that(prctl(get_child_subreaper, ctypes.byref(previous), 0, 0, 0), eq=0)
    tests.tm.that(prctl(set_child_subreaper, 1, 0, 0, 0), eq=0)
    try:
        yield True
    finally:
        tests.tm.that(prctl(set_child_subreaper, previous.value, 0, 0, 0), eq=0)


def _survivor_acknowledged(probe: Path, acknowledgement: Path) -> bool:
    """Ask an owned descendant to prove it is still able to execute.

    Returns:
        The resulting ``bool``.

    """
    probe.touch()
    acknowledgement_deadline = time.monotonic() + 0.5
    while not acknowledgement.exists() and time.monotonic() < acknowledgement_deadline:
        time.sleep(0.01)
    return acknowledgement.exists()


def _assert_owned_descendant_stopped(
    process_info: Path,
    probe: Path,
    acknowledgement: Path,
) -> None:
    """Prove no owned descendant can execute and clean an observed failure."""
    child_survived = _survivor_acknowledged(probe, acknowledgement)
    if child_survived:
        os.kill(int(process_info.read_text(encoding="utf-8")), signal.SIGTERM)
    tests.tm.fail(child_survived)


def _assert_timeout_empties_descendants[
    Output: (p.Cli.CommandOutput | p.Cli.CommandBytesOutput),
](
    tmp_path: Path,
    execute: Callable[[tuple[str, ...]], p.Result[Output]],
    assert_timeout: Callable[[p.Result[Output]], None],
) -> None:
    process_info = tmp_path / "captured-process-info"
    survivor_probe = tmp_path / "captured-survivor-probe"
    survivor_ack = tmp_path / "captured-survivor-ack"
    child = (
        "import os,pathlib,sys,time;"
        "info=pathlib.Path(sys.argv[1]);probe=pathlib.Path(sys.argv[2]);"
        "ack=pathlib.Path(sys.argv[3]);info.write_text(str(os.getpid()));"
        "\nwhile True:\n"
        " if probe.exists(): ack.touch()\n"
        " time.sleep(.01)"
    )
    parent = (
        "import pathlib,subprocess,sys,time;"
        f"subprocess.Popen([sys.executable,'-c',{child!r},"
        "sys.argv[1],sys.argv[2],sys.argv[3]],stdout=subprocess.DEVNULL,"
        "stderr=subprocess.DEVNULL);"
        "info=pathlib.Path(sys.argv[1]);"
        "\nwhile not info.exists():\n time.sleep(.01)\n"
        "time.sleep(30)"
    )

    result = execute((
        sys.executable,
        "-c",
        parent,
        str(process_info),
        str(survivor_probe),
        str(survivor_ack),
    ))

    assert_timeout(result)
    _assert_owned_descendant_stopped(process_info, survivor_probe, survivor_ack)


def _timed_out_outcome[Output: (p.Cli.CommandOutput | p.Cli.CommandBytesOutput)](
    result: p.Result[Output],
) -> None:
    """Raw and byte runners report the timeout as an observed outcome."""
    tests.tm.ok(result)
    tests.tm.ok(result.value.outcome.timed_out)


def _timed_out_failure(result: p.Result[p.Cli.CommandOutput]) -> None:
    """Refuse a timed-out child as a failure through the checked runner."""
    tests.tm.fail(result, has="timed_out=True")


def _execute_raw_with_deadline(
    command: tuple[str, ...],
) -> p.Result[p.Cli.CommandOutput]:
    """Run the raw text runner against a one-second deadline.

    Returns:
        The resulting ``p.Result[p.Cli.CommandOutput]``.

    """
    return tests.u.Cli().run(command, tests.m.Cli.RunRequest(timeout=1, check=False))


def _execute_checked_with_deadline(
    command: tuple[str, ...],
) -> p.Result[p.Cli.CommandOutput]:
    """Run the checked text runner against a one-second deadline.

    Returns:
        The resulting ``p.Result[p.Cli.CommandOutput]``.

    """
    return tests.u.Cli().run(command, tests.m.Cli.RunRequest(timeout=1))


def _execute_bytes_with_deadline(
    command: tuple[str, ...],
) -> p.Result[p.Cli.CommandOutput]:
    """Run the byte runner against a one-second deadline.

    Returns:
        The resulting ``p.Result[p.Cli.CommandOutput]``.

    """
    return tests.u.Cli().run(
        command,
        tests.m.Cli.RunRequest(
            timeout=1, check=False, output=c.Cli.ProcessOutputMode.BYTES
        ),
    )


class TestsFlextCliRuntimeProcessContainment:
    """Prove pre-spawn signals, deadline escalation, and empty boundaries."""

    class InterruptingCommand(UserList[str]):
        """Raise SIGTERM when the native process runner iterates the command."""

        @override
        def __iter__(self) -> Iterator[str]:
            signal.raise_signal(signal.SIGTERM)
            return super().__iter__()

    @staticmethod
    def test_unchecked_timeout_leaves_no_descendant(tmp_path: Path) -> None:
        """Return only after the captured text runner empties its owned boundary."""
        _assert_timeout_empties_descendants(
            tmp_path,
            _execute_raw_with_deadline,
            _timed_out_outcome,
        )

    @staticmethod
    def test_run_timeout_leaves_no_descendant(tmp_path: Path) -> None:
        """Fail on timeout only after the checked runner empties its owned boundary."""
        _assert_timeout_empties_descendants(
            tmp_path,
            _execute_checked_with_deadline,
            _timed_out_failure,
        )

    @staticmethod
    def test_bytes_output_timeout_leaves_no_descendant(tmp_path: Path) -> None:
        """Return only after the byte runner empties its owned boundary."""
        _assert_timeout_empties_descendants(
            tmp_path,
            _execute_bytes_with_deadline,
            _timed_out_outcome,
        )

    @staticmethod
    def test_return_proves_owned_process_boundary_empty(tmp_path: Path) -> None:
        """Test return proves owned process boundary empty."""
        process_info = tmp_path / "boundary-process-info"
        survivor_probe = tmp_path / "boundary-survivor-probe"
        survivor_ack = tmp_path / "boundary-survivor-ack"
        nested = (
            "import os,pathlib,sys,time;"
            "info=pathlib.Path(sys.argv[1]);probe=pathlib.Path(sys.argv[2]);"
            "ack=pathlib.Path(sys.argv[3]);info.write_text(str(os.getpid()));"
            "\nwhile True:\n"
            " if probe.exists(): ack.touch()\n"
            " time.sleep(.01)"
        )
        root = (
            "import pathlib,subprocess,sys,time;"
            f"subprocess.Popen([sys.executable,'-c',{nested!r},"
            "sys.argv[1],sys.argv[2],sys.argv[3]],"
            "stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);"
            "info=pathlib.Path(sys.argv[1]);"
            "\nwhile not info.exists():\n time.sleep(.01)"
        )

        result = (
            tests.u
            .Cli()
            .run(
                [
                    sys.executable,
                    "-c",
                    root,
                    str(process_info),
                    str(survivor_probe),
                    str(survivor_ack),
                ],
                tests.m.Cli.RunRequest(
                    deadline=_deadline(seconds=2.0, grace=0.8),
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=tmp_path / "boundary.log",
                ),
            )
            .map(lambda output: output.outcome)
        )

        tests.tm.ok(result)
        tests.tm.that(result.value.raw_return_code, eq=0)
        _assert_owned_descendant_stopped(process_info, survivor_probe, survivor_ack)

    @staticmethod
    @pytest.mark.slow
    @pytest.mark.skipif(sys.platform != "linux", reason="reads the Linux /proc")
    def test_finished_command_never_reads_the_host_process_table() -> None:
        """A command whose group is gone costs no scan of unrelated processes."""
        probe = (
            "import re,sys\n"
            "from flext_cli import u\n"
            "reads=[]\n"
            "def audit(event,args):\n"
            " if event=='open' and re.fullmatch(r'/proc/[0-9]+/stat',str(args[0])):\n"
            "  reads.append(args[0])\n"
            "sys.addaudithook(audit)\n"
            "assert u.Cli.run([sys.executable,'-c','pass']).success\n"
            "print(len(reads))"
        )

        result = tests.u.Cli().run([sys.executable, "-c", probe])

        tests.tm.ok(result)
        tests.tm.that(result.value.stdout.strip(), eq="0")

    @staticmethod
    @pytest.mark.parametrize("signal_number", [signal.SIGINT, signal.SIGTERM])
    def test_manual_signal_is_forwarded_without_exit_normalization(
        tmp_path: Path,
        signal_number: signal.Signals,
    ) -> None:
        """Test manual signal is forwarded without exit normalization."""
        ready = tmp_path / f"child-ready-{signal_number}"
        output_file = tmp_path / f"manual-{signal_number}.log"
        child = (
            "import pathlib,signal,sys,time;"
            "signal.signal(signal.SIGINT,signal.SIG_IGN);"
            "signal.signal(signal.SIGTERM,signal.SIG_IGN);"
            "pathlib.Path(sys.argv[1]).touch();time.sleep(30)"
        )
        signaler_errors: list[str] = []

        def signal_when_ready() -> None:
            ready_deadline = time.monotonic() + 1.0
            while not ready.exists() and time.monotonic() < ready_deadline:
                time.sleep(0.005)
            if ready.exists():
                signal.raise_signal(signal_number)
            else:
                signaler_errors.append("child did not become ready")

        signaler = threading.Thread(target=signal_when_ready, daemon=False)
        signaler.start()
        signal_started = time.monotonic()
        result = (
            tests.u
            .Cli()
            .run(
                [sys.executable, "-c", child, str(ready)],
                tests.m.Cli.RunRequest(
                    deadline=_deadline(seconds=3.0, grace=1.0),
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=output_file,
                ),
            )
            .map(lambda output: output.outcome)
        )
        signaler.join(timeout=1.0)

        tests.tm.ok(result)
        tests.tm.that(result.value.raw_return_code, eq=-signal_number)
        tests.tm.that(signaler_errors, eq=[])
        tests.tm.fail(signaler.is_alive())
        tests.tm.that(time.monotonic() - signal_started, lt=6.0)

    @staticmethod
    def test_pre_spawn_signal_is_captured_before_command_materialization(
        tmp_path: Path,
    ) -> None:
        """Test pre spawn signal is captured before command materialization."""
        marker = tmp_path / "must-not-spawn"
        result = (
            tests.u
            .Cli()
            .run(
                TestsFlextCliRuntimeProcessContainment.InterruptingCommand([
                    sys.executable,
                    "-c",
                    "import pathlib,sys;pathlib.Path(sys.argv[1]).touch()",
                    str(marker),
                ]),
                tests.m.Cli.RunRequest(
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=tmp_path / "pre-spawn.log",
                ),
            )
            .map(lambda output: output.outcome)
        )

        tests.tm.ok(result)
        tests.tm.that(result.value.raw_return_code, eq=-signal.SIGTERM)
        tests.tm.fail(marker.exists())

    @staticmethod
    def test_deadline_forwards_interrupt_before_forced_cleanup(
        tmp_path: Path,
    ) -> None:
        """Test deadline forwards interrupt before forced cleanup."""
        output_file = tmp_path / "interrupt.log"
        script = (
            "import os,signal,time;"
            "handler=lambda *_: (os.write(1,b'interrupted\\n'),raise_exit())[0];"
            "raise_exit=lambda: (_ for _ in ()).throw(SystemExit(0));"
            "signal.signal(signal.SIGINT,handler);"
            "signal.signal(getattr(signal,'SIGBREAK',signal.SIGINT),handler);"
            "time.sleep(30)"
        )
        cli = tests.u.Cli()
        request = tests.m.Cli.RunRequest(
            deadline=_deadline(seconds=1.2, grace=0.6),
            check=False,
            output=c.Cli.ProcessOutputMode.FILE,
            output_file=output_file,
        )
        started = time.monotonic()

        result = cli.run([sys.executable, "-c", script], request).map(
            lambda output: output.outcome
        )

        tests.tm.ok(result)
        tests.tm.that(result.value.raw_return_code, eq=0)
        tests.tm.ok(result.value.timed_out)
        tests.tm.that(output_file.read_bytes(), has=b"interrupted")
        tests.tm.that(time.monotonic() - started, lt=1.2)

    @staticmethod
    def test_unreaped_exited_member_counts_as_gone(
        tmp_path: Path,
    ) -> None:
        """An exited member nobody reaped yet leaves the boundary empty.

        The root and its same-group child ignore the soft signals, so the
        deadline kills both. While this process is the child subreaper and
        does not wait, the orphaned child stays a zombie member of the owned
        group, exactly as under an init that reaps lazily. ADR-039: an exited
        member holds no execution and counts as gone, so the run returns the
        timed-out outcome with the kill exit on every platform.
        """
        process_info = tmp_path / "orphan-process-info"
        ignore_soft_signals = (
            "import pathlib,signal,subprocess,sys,time;"
            "signal.signal(signal.SIGINT,signal.SIG_IGN);"
            "signal.signal(signal.SIGTERM,signal.SIG_IGN);"
        )
        child = (
            f"{ignore_soft_signals}import os;"
            "pathlib.Path(sys.argv[1]).write_text(str(os.getpid()));time.sleep(30)"
        )
        root = (
            f"{ignore_soft_signals}"
            f"subprocess.Popen([sys.executable,'-c',{child!r},sys.argv[1]]);"
            "info=pathlib.Path(sys.argv[1]);"
            "\nwhile not info.exists() or not info.read_text():\n time.sleep(.01)\n"
            "time.sleep(30)"
        )

        with _unreaped_orphans() as retained:
            result = (
                tests.u
                .Cli()
                .run(
                    [sys.executable, "-c", root, str(process_info)],
                    tests.m.Cli.RunRequest(
                        deadline=_deadline(seconds=3.0, grace=1.0),
                        check=False,
                        output=c.Cli.ProcessOutputMode.FILE,
                        output_file=tmp_path / "orphan.log",
                    ),
                )
                .map(lambda output: output.outcome)
            )
            orphan = int(process_info.read_text(encoding="utf-8"))
            if retained:
                os.waitpid(orphan, 0)

        outcome = tests.tm.ok(result)
        tests.tm.ok(outcome.timed_out)
        tests.tm.that(outcome.raw_return_code, eq=-signal.SIGKILL)

    @staticmethod
    def test_interrupt_with_a_cleanup_failure_keeps_its_diagnostic() -> None:
        """A forwarded interrupt whose cleanup failed chains that diagnostic."""
        diagnostic = "owned process boundary was not empty before return: pid=1"
        failed = tests.r[bool].fail(
            diagnostic,
            error_data={
                c.Cli.PROCESS_EXIT_CODE_KEY: -signal.SIGINT,
                c.Cli.PROCESS_TIMED_OUT_KEY: False,
                c.Cli.PROCESS_FORWARDED_SIGNAL_KEY: signal.SIGINT,
            },
        )

        with pytest.raises(SystemExit) as raised:
            tests.u.Cli.process_raise_if_interrupted(failed)

        tests.tm.that(raised.value.code, eq=-signal.SIGINT)
        tests.tm.that(str(raised.value.__cause__), eq=diagnostic)

    @staticmethod
    def test_deadline_kills_recursive_process_tree(tmp_path: Path) -> None:
        """Test deadline kills recursive process tree."""
        output_file = tmp_path / "tree.log"
        process_info = tmp_path / "process-info"
        survivor_probe = tmp_path / "survivor-probe"
        survivor_ack = tmp_path / "survivor-ack"
        child = (
            "import os,pathlib,signal,sys,time;"
            "signal.signal(signal.SIGINT,signal.SIG_IGN);"
            "info=pathlib.Path(sys.argv[1]);probe=pathlib.Path(sys.argv[2]);"
            "ack=pathlib.Path(sys.argv[3]);info.write_text(str(os.getpid()));"
            "\nwhile True:\n"
            " if probe.exists(): ack.touch()\n"
            " time.sleep(.01)"
        )
        parent = (
            "import signal,subprocess,sys,time;"
            "signal.signal(signal.SIGINT,signal.SIG_IGN);"
            f"subprocess.Popen([sys.executable,'-c',{child!r},"
            "sys.argv[1],sys.argv[2],sys.argv[3]]);"
            "time.sleep(30)"
        )
        started = time.monotonic()

        result = (
            tests.u
            .Cli()
            .run(
                [
                    sys.executable,
                    "-c",
                    parent,
                    str(process_info),
                    str(survivor_probe),
                    str(survivor_ack),
                ],
                tests.m.Cli.RunRequest(
                    deadline=_deadline(seconds=1.5, grace=0.7),
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=output_file,
                ),
            )
            .map(lambda output: output.outcome)
        )

        tests.tm.ok(result)
        tests.tm.that(result.value.raw_return_code, eq=-signal.SIGTERM)
        tests.tm.ok(result.value.timed_out)
        tests.tm.ok(process_info.exists())
        _assert_owned_descendant_stopped(process_info, survivor_probe, survivor_ack)
        tests.tm.that(time.monotonic() - started, lt=2.0)
