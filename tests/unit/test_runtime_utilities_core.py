"""Tests for ``FlextCliUtilitiesCli`` runtime core run/capture operations.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import signal
import socket
import sys
import threading
import time
from pathlib import Path
from typing import cast

import pytest
from flext_infra import FlextInfraTestRunner

from tests import FlextCliUtilitiesCli, c, m, p, tm, u

_OUTPUT_CASES = FlextInfraTestRunner.nodes.mark.parametrize(
    "case",
    m.Tests.RuntimeCommandCase.output_cases(),
    ids=m.Tests.RuntimeCommandCase.id_for,
)


def fixtures_path(name: str) -> str:
    """Return the absolute path of one tests/fixtures helper script.

    Returns:
        The absolute path of one tests/fixtures helper script.

    """
    return str(Path(__file__).resolve().parent.parent / "fixtures" / name)


def read_recorded_pid(pid_file: Path) -> int:
    """Return the descendant pid a leader recorded before exiting.

    Returns:
        The descendant pid a leader recorded before exiting.

    """
    deadline = time.monotonic() + 10
    while not pid_file.exists() and time.monotonic() < deadline:
        time.sleep(0.05)
    return int(pid_file.read_text(encoding="utf-8").strip())


def _start_session_descendant(
    runner: FlextCliUtilitiesCli,
    pid_file: Path,
    sentinel: Path,
    mode: str,
) -> tuple[p.Cli.ManagedProcess, int]:
    """Start one session-leader descendant and await its recorded pid.

    Returns:
        The started process and its recorded positive descendant pid.

    """
    result = runner.process_start(
        [
            sys.executable,
            fixtures_path("process_session_descendant.py"),
            str(sentinel),
            mode,
            str(pid_file),
        ],
        start_new_session=True,
    )
    process = tm.ok(result)
    tm.ok(process.wait(timeout=10))
    descendant_pid = read_recorded_pid(pid_file)
    tm.ok(descendant_pid > 0)
    return process, descendant_pid


@FlextInfraTestRunner.nodes.fixture
def runner() -> FlextCliUtilitiesCli:
    """Provide the public process facade to synchronous and managed consumers.

    Returns:
        The public CLI process utility instance.

    """
    return FlextCliUtilitiesCli()


class TestsFlextCliUtilitiesRuntimeCore:
    """Synchronous run and capture behavior through the public process facade."""

    @staticmethod
    def test_unchecked_remove_env_keys_strips_inherited_values(
        runner: FlextCliUtilitiesCli,
    ) -> None:
        """Verify that unchecked u.Cli.run remove env keys strips inherited values."""
        result = runner.run(
            ["sh", "-c", 'printf %s "${TEST_RUNTIME_INHERITED:-missing}"'],
            m.Cli.RunRequest(
                env={"TEST_RUNTIME_INHERITED": "should-not-leak"},
                remove_env_keys=("TEST_RUNTIME_INHERITED",),
                check=False,
            ),
        )

        output = m.Cli.CommandOutput.model_validate(tm.ok(result))
        tm.that(output.stdout, eq="missing")

    @staticmethod
    def _case_output(
        result: p.Result[p.Cli.CommandOutput],
        case: p.Tests.RuntimeCommandCase,
    ) -> p.Cli.CommandOutput:
        """Validate one successful case result and its stdout expectation.

        Returns:
            The validated command output for the declared case.

        """
        output = m.Cli.CommandOutput.model_validate(tm.ok(result))
        if case.stdout_has:
            tm.that(output.stdout, has=case.stdout_has)
        return output

    @staticmethod
    @pytest.mark.parametrize(
        "case",
        m.Tests.RuntimeCommandCase.unchecked_cases(),
        ids=m.Tests.RuntimeCommandCase.id_for,
    )
    def test_unchecked_cases(
        runner: FlextCliUtilitiesCli,
        tmp_path: Path,
        case: p.Tests.RuntimeCommandCase,
    ) -> None:
        """Verify that unchecked u.Cli.run cases."""
        cwd = tmp_path if case.use_tmp_path else None
        result = runner.run(
            case.command,
            m.Cli.RunRequest(
                env=case.env,
                input_data=case.input_data,
                cwd=cwd,
                timeout=case.timeout,
                check=False,
            ),
        )
        if case.expect_success:
            output = TestsFlextCliUtilitiesRuntimeCore._case_output(result, case)
            if case.stderr_has:
                tm.that(output.stderr, has=case.stderr_has)
            if case.use_tmp_path:
                tm.that(output.stdout.strip(), eq=str(tmp_path))
            if case.exit_code is not None:
                tm.that(
                    (
                        FlextCliUtilitiesCli.process_succeeded(output.outcome),
                        output.outcome.raw_return_code,
                    ),
                    eq=(case.exit_code == c.Cli.EXIT_CODE_SUCCESS, case.exit_code),
                )

            tm.that(output.outcome.timed_out, eq=case.timed_out)
            return
        tm.fail(result, has=case.error_has)

    @staticmethod
    @_OUTPUT_CASES
    def test_run_cases(
        runner: FlextCliUtilitiesCli,
        tmp_path: Path,
        case: p.Tests.RuntimeCommandCase,
    ) -> None:
        """Verify that run cases."""
        cwd = tmp_path if case.use_tmp_path else None
        result = runner.run(
            case.command,
            m.Cli.RunRequest(
                env=case.env, input_data=case.input_data, cwd=cwd, timeout=case.timeout
            ),
        )
        if case.expect_success:
            output = TestsFlextCliUtilitiesRuntimeCore._case_output(result, case)
            if case.use_tmp_path:
                tm.that(output.stdout.strip(), eq=str(tmp_path))
            tm.that(output.outcome.timed_out, eq=case.timed_out)
            return
        tm.fail(result, has=case.error_has)

    @staticmethod
    @_OUTPUT_CASES
    def test_capture_cases(
        runner: FlextCliUtilitiesCli,
        tmp_path: Path,
        case: p.Tests.RuntimeCommandCase,
    ) -> None:
        """Verify that capture cases."""
        cwd = tmp_path if case.use_tmp_path else None
        result = runner.run(
            case.command,
            m.Cli.RunRequest(
                env=case.env, input_data=case.input_data, cwd=cwd, timeout=case.timeout
            ),
        ).map(lambda output: output.stdout.strip())
        if case.expect_success:
            output = u.type_adapter(str).validate_python(tm.ok(result))
            if case.use_tmp_path:
                tm.that(output, eq=str(tmp_path))
                return
            tm.that(output, eq=case.expected)
            return
        tm.fail(result, has=case.error_has)

    @staticmethod
    def test_bytes_output_accepts_text_and_binary_stdin(
        runner: FlextCliUtilitiesCli,
    ) -> None:
        """Verify BYTES output accepts str or bytes stdin and echoes byte-exact."""
        for payload, expected in (
            ("text-payload", b"text-payload"),
            (b"\x00\xff\x01", b"\x00\xff\x01"),
        ):
            output = tm.ok(
                runner.run(
                    ("cat",),
                    m.Cli.RunRequest(
                        input_data=payload,
                        output=c.Cli.ProcessOutputMode.BYTES,
                    ),
                ),
            )
            tm.that(output.stdout_bytes, eq=expected)

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.slow
    def test_default_options_match_omitted_options(
        runner: FlextCliUtilitiesCli,
    ) -> None:
        """Public model defaults and omitted options produce equivalent outputs."""
        defaults = m.Cli.ProcessOptions()
        tm.ok(isinstance(cast("object", defaults), p.Cli.ProcessOptions))
        command = (
            sys.executable,
            "-c",
            (
                "import sys; print('default-output'); "
                "print('default-error', file=sys.stderr)"
            ),
        )
        explicit = m.Cli.RunRequest.model_validate(dict(defaults))
        implicit_text = tm.ok(runner.run(command))
        explicit_text = tm.ok(runner.run(command, explicit))
        tm.that(explicit_text.stdout, eq=implicit_text.stdout)
        tm.that(explicit_text.stderr, eq=implicit_text.stderr)
        tm.that(explicit_text.outcome, eq=implicit_text.outcome)
        as_bytes = {"output": c.Cli.ProcessOutputMode.BYTES}
        implicit_bytes = tm.ok(runner.run(command, m.Cli.RunRequest(**as_bytes)))
        explicit_bytes = tm.ok(
            runner.run(
                command,
                m.Cli.RunRequest.model_validate({**dict(defaults), **as_bytes}),
            ),
        )
        tm.that(explicit_bytes.stdout_bytes, eq=implicit_bytes.stdout_bytes)
        tm.that(explicit_bytes.stderr_bytes, eq=implicit_bytes.stderr_bytes)
        tm.that(explicit_bytes.outcome, eq=implicit_bytes.outcome)

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.slow
    def test_checked_rejects_a_real_timeout(runner: FlextCliUtilitiesCli) -> None:
        """A terminated child cannot become a successful boolean receipt."""
        result = runner.run(
            [sys.executable, "-c", "import time; time.sleep(10)"],
            m.Cli.RunRequest(timeout=1),
        ).map(lambda _: True)
        tm.fail(result, has="timed_out=True")
        tm.that(result.error_code, none=True)
        tm.that(
            tm.not_none(result.error_data)[c.Cli.PROCESS_TIMED_OUT_KEY],
            eq=True,
        )

    @staticmethod
    def test_run_capture_false_empties_captured_output(
        runner: FlextCliUtilitiesCli,
    ) -> None:
        """Verify run(capture=False) streams live: captured stdout is empty, exit ok."""
        result = runner.run(
            ("sh", "-c", "echo streamed-line"),
            m.Cli.RunRequest(output=c.Cli.ProcessOutputMode.INHERIT),
        )
        output = m.Cli.CommandOutput.model_validate(tm.ok(result))
        tm.ok(FlextCliUtilitiesCli.process_succeeded(output.outcome))
        tm.that(output.stdout, eq="")
        tm.that(output.stderr, eq="")

    @staticmethod
    def test_run_capture_true_default_still_captures(
        runner: FlextCliUtilitiesCli,
    ) -> None:
        """Verify run() default capture=True still captures stdout."""
        result = runner.run(("echo", "captured-line"))
        output = m.Cli.CommandOutput.model_validate(tm.ok(result))
        tm.that(output.stdout, has="captured-line")

    @staticmethod
    def test_inherit_output_streams_and_exit_checks(
        runner: FlextCliUtilitiesCli,
    ) -> None:
        """Verify INHERIT output streams and fails closed on failure."""
        ok_result = runner.run(
            ("sh", "-c", "echo live-ok"),
            m.Cli.RunRequest(output=c.Cli.ProcessOutputMode.INHERIT),
        )
        ok_output = m.Cli.CommandOutput.model_validate(tm.ok(ok_result))
        tm.that(ok_output.stdout, eq="")
        tm.ok(FlextCliUtilitiesCli.process_succeeded(ok_output.outcome))
        tm.fail(
            runner.run(
                ("sh", "-c", "exit 7"),
                m.Cli.RunRequest(output=c.Cli.ProcessOutputMode.INHERIT),
            ),
            has="failed",
        )


@FlextInfraTestRunner.nodes.mark.slow
class TestsFlextCliManagedProcesses:
    """Managed process streams, descriptor inheritance and lifecycle operations."""

    @staticmethod
    def test_process_start_wait_captures_stdout(runner: FlextCliUtilitiesCli) -> None:
        """Verify that process start wait captures stdout."""
        result = runner.process_start([sys.executable, "-c", "print('managed-ok')"])
        tm.ok(result)
        process = result.value

        tm.ok(process.pid > 0)
        tm.that(process.poll(), eq=None)
        wait_result = process.wait(timeout=5)
        tm.ok(wait_result, eq=0)
        tm.that(process.returncode, eq=0)
        tm.that(process.stdout.strip(), eq="managed-ok")
        tm.that(process.stderr, eq="")

    @staticmethod
    @pytest.mark.parametrize("marked", ["ManagedProcess"])
    def test_marked_managed_process_warns_and_keeps_its_contract(
        runner: FlextCliUtilitiesCli, marked: str
    ) -> None:
        """The marked class names its replacement and still drives a child."""
        child = runner.process_start([sys.executable, "-c", "pass"]).unwrap()
        with pytest.warns(DeprecationWarning, match=rf"^compat: u\.Cli\.{marked} "):
            process = getattr(u.Cli, marked)(child, cwd=None, env=None)
        tm.that(process.pid, eq=child.pid)
        tm.ok(child.wait(timeout=5), eq=0)
        tm.that(process.returncode, eq=0)

    @staticmethod
    @pytest.mark.parametrize("marked", ["SignalWave"])
    def test_marked_signal_wave_warns_and_keeps_its_contract(marked: str) -> None:
        """The marked class names its replacement and still broadcasts a signal."""
        with pytest.warns(DeprecationWarning, match=rf"^compat: u\.Cli\.{marked} "):
            wave = getattr(u.Cli, marked)()
        received: list[int] = []
        wake = threading.Event()
        unsubscribe = wave.subscribe(received, wake)
        wave.broadcast(signal.SIGTERM)
        unsubscribe()
        wave.broadcast(signal.SIGINT)
        tm.that(received, eq=[signal.SIGTERM])
        tm.ok(wake.is_set())

    @staticmethod
    def test_process_start_inherits_streams(
        runner: FlextCliUtilitiesCli,
        capfd: pytest.CaptureFixture[str],
    ) -> None:
        """A supervised child forwards inherited stdout and stderr."""
        script = (
            "import sys; print('inherited-out'); "
            "print('inherited-error', file=sys.stderr)"
        )
        child = runner.process_start(
            [sys.executable, "-c", script],
            capture=False,
            start_new_session=True,
        ).unwrap()
        tm.ok(child.wait(timeout=5), eq=0)
        captured = capfd.readouterr()
        tm.that(captured.out.strip(), eq="inherited-out")
        tm.that(captured.err.strip(), eq="inherited-error")
        tm.that((child.stdout, child.stderr), eq=("", ""))

    @staticmethod
    def test_process_start_inherited_stdin_data_reaches_child(
        runner: FlextCliUtilitiesCli,
        capfd: pytest.CaptureFixture[str],
    ) -> None:
        """Data on the parent's descriptor 0 reaches an inheriting child."""
        read_end, write_end = os.pipe()
        try:
            os.write(write_end, b"inherited-input\n")
        finally:
            os.close(write_end)
        saved_stdin = os.dup(0)
        try:
            os.dup2(read_end, 0)
            child = runner.process_start(
                [
                    sys.executable,
                    "-c",
                    "import sys; print(sys.stdin.readline().strip())",
                ],
                capture=False,
                start_new_session=True,
            ).unwrap()
            tm.ok(child.wait(timeout=5), eq=0)
        finally:
            os.dup2(saved_stdin, 0)
            os.close(saved_stdin)
            os.close(read_end)
        tm.that(capfd.readouterr().out.strip(), eq="inherited-input")

    @staticmethod
    @pytest.mark.parametrize("inherit_environment", [False, True])
    def test_process_start_respects_environment_inheritance(
        *, inherit_environment: bool
    ) -> None:
        """A real managed child receives only the elected environment sources."""
        script = (
            "import sys; from flext_cli import m, u; "
            "child = u.Cli.process_start("
            "[sys.executable, '-c', "
            "\"import os; print(os.environ.get('FLEXT_PARENT_ONLY', 'absent')); "
            "print(os.environ['FLEXT_CHILD_ONLY'])\"], "
            "options=m.Cli.ProcessOptions("
            "inherit_environment=sys.argv[1] == 'True', "
            "env={'FLEXT_CHILD_ONLY': 'child'})).unwrap(); "
            "status = child.wait(timeout=5).unwrap(); "
            "print(child.stdout, end=''); sys.exit(status)"
        )
        output = tm.ok(
            u.Cli.run(
                [sys.executable, "-c", script, str(inherit_environment)],
                m.Cli.RunRequest(env={"FLEXT_PARENT_ONLY": "parent"}, check=False),
            ),
        )
        tm.ok(FlextCliUtilitiesCli.process_succeeded(output.outcome))
        tm.that(
            output.stdout.splitlines(),
            eq=["parent" if inherit_environment else "absent", "child"],
        )

    @staticmethod
    @pytest.mark.parametrize("start_new_session", [False, True])
    def test_process_start_session_ownership(
        runner: FlextCliUtilitiesCli,
        *,
        start_new_session: bool,
    ) -> None:
        """The public child boundary either retains or owns its POSIX session."""
        child = tm.ok(
            runner.process_start(
                [sys.executable, "-c", "import os; print(os.getsid(0), os.getpgrp())"],
                start_new_session=start_new_session,
            ),
        )
        tm.that(tm.ok(child.wait(timeout=5)), eq=0)
        session, group = (int(value) for value in child.stdout.split())
        tm.that(session, eq=child.pid if start_new_session else os.getsid(0))
        tm.that(group, eq=child.pid if start_new_session else os.getpgrp())

    @staticmethod
    def test_process_start_passes_only_the_declared_descriptors(
        runner: FlextCliUtilitiesCli,
    ) -> None:
        """A child inherits exactly the descriptors the caller declares."""
        parent_end, child_end = socket.socketpair()
        try:
            script = (
                "import socket, sys; "
                "conn = socket.socket(fileno=int(sys.argv[1])); "
                "conn.sendall(b'ready'); conn.close()"
            )
            result = runner.process_start(
                [sys.executable, "-c", script, str(child_end.fileno())],
                options=m.Cli.ProcessOptions(pass_fds=(child_end.fileno(),)),
            )
            tm.ok(result)
            process = result.value
            child_end.close()
            parent_end.settimeout(5)
            tm.that(parent_end.recv(16), eq=b"ready")
            wait_result = process.wait(timeout=5)
            tm.ok(wait_result, eq=0)
        finally:
            parent_end.close()

    @staticmethod
    def test_process_start_honors_cwd_env_and_stderr(
        runner: FlextCliUtilitiesCli,
        tmp_path: Path,
    ) -> None:
        """Verify that process start honors cwd env and stderr."""
        script = (
            "import os, pathlib, sys; "
            "print(pathlib.Path.cwd()); "
            "print(os.environ['FLEXT_CLI_PROCESS_TEST']); "
            "print('err-marker', file=sys.stderr)"
        )
        result = runner.process_start(
            [sys.executable, "-c", script],
            cwd=tmp_path,
            options=m.Cli.ProcessOptions(env={"FLEXT_CLI_PROCESS_TEST": "env-ok"}),
        )
        tm.ok(result)
        process = result.value

        tm.that(process.cwd, eq=tmp_path)
        process_env = process.env
        process_env = tm.not_none(process_env)
        tm.that(process_env["FLEXT_CLI_PROCESS_TEST"], eq="env-ok")
        wait_result = process.wait(timeout=5)
        tm.ok(wait_result)
        stdout_lines = process.stdout.splitlines()
        tm.that(stdout_lines[0], eq=str(tmp_path))
        tm.that(stdout_lines[1], eq="env-ok")
        tm.that(process.stderr.strip(), eq="err-marker")

    @staticmethod
    def test_process_start_forwards_passed_file_descriptors(
        runner: FlextCliUtilitiesCli,
    ) -> None:
        """Verify the public process owner forwards one inherited descriptor."""
        read_fd, write_fd = os.pipe()
        try:
            script = "import os, sys; os.write(int(sys.argv[1]), b'fd-forwarded')"
            result = runner.process_start(
                [sys.executable, "-c", script, str(write_fd)],
                options=m.Cli.ProcessOptions(pass_fds=(write_fd,)),
            )
            os.close(write_fd)
            write_fd = -1
            process = tm.ok(result)
            tm.that(tm.ok(process.wait(timeout=5)), eq=0)
            tm.that(os.read(read_fd, len(b"fd-forwarded")), eq=b"fd-forwarded")
        finally:
            os.close(read_fd)
            if write_fd >= 0:
                os.close(write_fd)

    @staticmethod
    def test_process_start_timeout_then_terminate(runner: FlextCliUtilitiesCli) -> None:
        """Verify that process start timeout then terminate."""
        result = runner.process_start([
            sys.executable,
            "-c",
            "import time; time.sleep(10)",
        ])
        tm.ok(result)
        process = result.value

        timeout_result = process.wait(timeout=0.01)
        tm.fail(timeout_result, has="timeout")
        tm.that(process.poll(), eq=None)
        tm.ok(process.terminate())
        wait_result = process.wait(timeout=5)
        tm.ok(wait_result)
        tm.ok(process.returncode is not None)

    @staticmethod
    def test_process_start_kill_lifecycle(runner: FlextCliUtilitiesCli) -> None:
        """Verify that process start kill lifecycle."""
        result = runner.process_start([
            sys.executable,
            "-c",
            "import time; time.sleep(10)",
        ])
        tm.ok(result)
        process = result.value

        tm.ok(process.kill())
        wait_result = process.wait(timeout=5)
        tm.ok(wait_result)
        tm.ok(process.returncode is not None)

    @staticmethod
    def test_process_start_terminate_reaches_leader_exited_descendants(
        runner: FlextCliUtilitiesCli,
        tmp_path: Path,
    ) -> None:
        """Verify session-leader terminate reaches descendants after leader exit."""
        sentinel = tmp_path / "terminated"
        pid_file = tmp_path / "descendant.pid"
        process, _descendant_pid = _start_session_descendant(
            runner,
            pid_file,
            sentinel,
            "terminate",
        )

        tm.ok(process.terminate())

        deadline = time.monotonic() + 10
        while not sentinel.exists() and time.monotonic() < deadline:
            time.sleep(0.05)
        tm.ok(sentinel.exists())
        tm.ok(process.kill())

    @staticmethod
    def test_process_start_kill_stops_leader_exited_descendants(
        runner: FlextCliUtilitiesCli,
        tmp_path: Path,
    ) -> None:
        """Verify session-leader kill stops descendants after leader exit."""
        pid_file = tmp_path / "descendant.pid"
        process, descendant_pid = _start_session_descendant(
            runner,
            pid_file,
            tmp_path / "unused",
            "sleep",
        )

        tm.ok(process.kill())

        deadline = time.monotonic() + 10
        gone = False
        while time.monotonic() < deadline:
            try:
                os.kill(descendant_pid, 0)
            except ProcessLookupError:
                gone = True
                break
            time.sleep(0.05)
        tm.ok(gone)

    @staticmethod
    def test_process_start_terminate_without_session_leaves_descendants(
        runner: FlextCliUtilitiesCli,
        tmp_path: Path,
    ) -> None:
        """Verify a non-session terminate targets only the exited leader."""
        sentinel = tmp_path / "terminated"
        pid_file = tmp_path / "descendant.pid"
        result = runner.process_start([
            sys.executable,
            fixtures_path("process_session_descendant.py"),
            str(sentinel),
            "terminate",
            str(pid_file),
        ])
        tm.ok(result)
        process = result.value

        tm.ok(process.wait(timeout=10))
        descendant_pid = read_recorded_pid(pid_file)
        tm.ok(descendant_pid > 0)
        tm.ok(process.terminate())

        time.sleep(0.5)
        tm.fail(sentinel.exists())
        os.kill(descendant_pid, signal.SIGKILL)
