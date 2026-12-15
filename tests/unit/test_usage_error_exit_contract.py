"""Behavioral tests for the CLI exit-code contract of result routes.

A usage error (missing or unknown option, input the request model rejects)
keeps the native usage exit code and help naming the option as typed, with no
log event. Every other final failure emits one FATAL through the elected native
composition. Each case runs a
real app through ``execute_app`` and ``finalize_result``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_infra
import pytest

import tests
from tests import c, m, p, t, u


@flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("preserve_logging")
class TestsFlextCliUsageErrorExitContract:
    """Usage errors and domain failures exit with distinct native codes."""

    class Request(m.BaseModel):
        """Request with a required option and a bounded one."""

        folder: str
        block: int = m.Field(default=1, gt=0)
        explode: bool = False
        raises: str = ""

    @staticmethod
    def _handler(request: t.Cli.ModelLike) -> p.Result[str]:
        if not isinstance(request, TestsFlextCliUsageErrorExitContract.Request):
            msg = "unexpected request type"
            raise TypeError(msg)
        if request.explode:
            return tests.r[str].fail("domain failure")
        if request.raises == "usage":
            invalid: t.JsonMapping = {"folder": "x", "block": 0}
            try:
                TestsFlextCliUsageErrorExitContract.Request.model_validate(invalid)
            except m.ValidationError as exc:
                u.Cli.framework_reject_input(exc, {"block": "--block"})
        return tests.r[str].ok(request.folder)

    @classmethod
    def _run(cls, args: t.StrSequence, records: list[p.LoggingRecord]) -> int:
        service = tests.FlextCli(
            runtime_settings=tests.settings.clone(
                log_level=c.LogLevel.INFO,
                debug=False,
                trace=False,
                async_logging=False,
            ),
            structlog_options=m.StructlogOptions(
                async_logging=False, observers=(records.append,)
            ),
        )
        app = service.create_app_with_common_params(name="usage-app", help_text="Usage")
        service.register_result_command(
            app,
            route=service.result_route(
                metadata=m.Cli.CommandMetadata(name="run", help_text="Run"),
                model_cls=cls.Request,
                handler=cls._handler,
                success_formatter=str,
            ),
        )
        return service.finalize_result(
            service.execute_app(app, prog_name="usage-app", args=args),
        )

    @pytest.mark.parametrize(
        ("args", "fragment"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                [], "--folder", id="missing-required-option"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                ["--folder", "x", "--nope"], "--nope", id="unknown-option"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                ["--folder", "x", "--block", "0"], "--block", id="model-validation"
            ),
        ],
    )
    def test_usage_error_exits_with_usage_code(
        self,
        args: t.StrSequence,
        fragment: str,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """A usage failure retains native help and emits no log event."""
        records: list[p.LoggingRecord] = []
        tests.tm.that(self._run(["run", *args], records), eq=c.Cli.EXIT_CODE_USAGE)
        tests.tm.that(records, eq=[])

        stderr = capsys.readouterr().err
        tests.tm.that(stderr, has=fragment)
        tests.tm.that(stderr, lacks="Traceback")
        tests.tm.that(stderr, has="Usage:")
        tests.tm.that(
            sum(line.startswith("Error:") for line in stderr.splitlines()),
            eq=1,
        )

    def test_unknown_command_is_native_usage_only(
        self,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """A mistyped command prints one native error, no log event, no traceback."""
        records: list[p.LoggingRecord] = []
        tests.tm.that(self._run(["not-a-command"], records), eq=c.Cli.EXIT_CODE_USAGE)
        tests.tm.that(records, eq=[])
        stderr = capsys.readouterr().err
        tests.tm.that(stderr, has="No such command")
        tests.tm.that(stderr, lacks="Traceback")
        tests.tm.that(stderr.lower(), lacks="critical")
        tests.tm.that(
            sum(line.startswith("Error:") for line in stderr.splitlines()),
            eq=1,
        )

    class ClickLikeError(Exception):
        """Exception with the Click renderer shape and a caller-chosen exit code."""

        def __init__(self, exit_code: int) -> None:
            """Store the exit code the failure reports."""
            super().__init__("click failure")
            self.exit_code = exit_code

        def show(self) -> None:
            """Render nothing; the shape alone is under test."""

    def test_usage_error_raised_inside_command_is_silent(
        self,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """A BadParameter raised by the command keeps native usage and no log."""
        records: list[p.LoggingRecord] = []
        tests.tm.that(
            self._run(["run", "--folder", "x", "--raises", "usage"], records),
            eq=c.Cli.EXIT_CODE_USAGE,
        )
        tests.tm.that(capsys.readouterr().err, has="--block")
        tests.tm.that(records, eq=[])

    @pytest.mark.parametrize(
        ("exit_code", "expected_exit", "critical"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                c.Cli.EXIT_CODE_FAILURE,
                c.Cli.EXIT_CODE_FAILURE,
                1,
                id="click-failure-exit-1",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                c.Cli.EXIT_CODE_USAGE,
                c.Cli.EXIT_CODE_USAGE,
                0,
                id="usage-exit-2",
            ),
        ],
    )
    def test_click_shaped_failure_logs_only_when_not_usage(
        self,
        exit_code: int,
        expected_exit: int,
        critical: int,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        """A Click-shaped failure is silent only with the usage exit code."""
        records: list[p.LoggingRecord] = []
        u.configure_structlog(
            settings=m.StructlogOptions(
                async_logging=False, observers=(records.append,)
            ),
        )
        failure = tests.r[bool].fail(
            "click failure", exception=self.ClickLikeError(exit_code)
        )
        tests.tm.that(tests.FlextCli.finalize_result(failure), eq=expected_exit)
        terminal = [
            record for record in records if record.level == c.LogLevel.CRITICAL.lower()
        ]
        tests.tm.that(len(terminal), eq=critical)
        if critical:
            tests.tm.that(capsys.readouterr().err, has="click failure")

    def test_domain_failure_exits_with_failure_code(
        self,
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """A domain failure keeps its exit code and one terminal event."""
        records: list[p.LoggingRecord] = []
        tests.tm.that(
            self._run(["run", "--folder", "x", "--explode"], records),
            eq=c.Cli.EXIT_CODE_FAILURE,
        )
        captured = capsys.readouterr()
        tests.tm.that(captured.out, eq="")
        tests.tm.that(captured.err.count("domain failure"), eq=1)
        terminal = [
            record for record in records if record.level == c.LogLevel.CRITICAL.lower()
        ]
        tests.tm.that(len(terminal), eq=1)
        tests.tm.that(terminal[0].message, eq="domain failure")

    def test_success_exits_with_success_code(self) -> None:
        """A valid invocation exits zero without a terminal failure event."""
        records: list[p.LoggingRecord] = []
        tests.tm.that(
            self._run(["run", "--folder", "x"], records),
            eq=c.Cli.EXIT_CODE_SUCCESS,
        )
        tests.tm.that(
            [
                record
                for record in records
                if record.level == c.LogLevel.CRITICAL.lower()
            ],
            eq=[],
        )
