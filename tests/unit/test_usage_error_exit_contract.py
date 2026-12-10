"""Behavioral tests for the CLI exit-code contract of result routes.

A usage error (missing or unknown option, input the request model rejects)
keeps the native usage exit code and help naming the option as typed. Every final
failure emits one FATAL through the elected native composition. Each case runs a
real app through ``execute_app`` and ``finalize_result``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import pytest

from tests import FlextCli, c, m, p, r, settings, t, tm, u


@c.Tests.MARK.usefixtures("preserve_logging")
class TestsFlextCliUsageErrorExitContract:
    """Usage errors and domain failures exit with distinct native codes."""

    class Request(m.BaseModel):
        """Request with a required option and a bounded one."""

        folder: str
        block: int = m.Field(default=1, gt=0)
        explode: bool = False

    @staticmethod
    def _handler(request: t.Cli.ModelLike) -> p.Result[str]:
        if not isinstance(request, TestsFlextCliUsageErrorExitContract.Request):
            msg = "unexpected request type"
            raise TypeError(msg)
        if request.explode:
            return r[str].fail("domain failure")
        return r[str].ok(request.folder)

    @classmethod
    def _run(cls, args: t.StrSequence, records: list[p.LoggingRecord]) -> int:
        service = FlextCli(
            runtime_settings=settings.clone(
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
            service.execute_app(app, prog_name="usage-app", args=["run", *args]),
        )

    @pytest.mark.parametrize(
        ("args", "fragment"),
        [
            u.Tests.param([], "--folder", id="missing-required-option"),
            u.Tests.param(["--folder", "x", "--nope"], "--nope", id="unknown-option"),
            u.Tests.param(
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
        """A usage failure retains native help and one terminal event."""
        records: list[p.LoggingRecord] = []
        tm.that(self._run(args, records), eq=c.Cli.EXIT_CODE_USAGE)
        terminal = [
            record for record in records if record.level == c.LogLevel.CRITICAL.lower()
        ]
        tm.that(len(terminal), eq=1)
        tm.that(terminal[0].exception, is_=p.Cli.UsageFailure)

        stderr = capsys.readouterr().err
        tm.that(stderr, has=fragment)
        tm.that(stderr, lacks="Traceback")
        tm.that(stderr, has="Usage:")
        tm.that(
            sum(line.startswith("Error:") for line in stderr.splitlines()),
            eq=1,
        )

    def test_domain_failure_exits_with_failure_code(
        self,
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """A domain failure keeps its exit code and one terminal event."""
        records: list[p.LoggingRecord] = []
        tm.that(
            self._run(["--folder", "x", "--explode"], records),
            eq=c.Cli.EXIT_CODE_FAILURE,
        )
        captured = capsys.readouterr()
        tm.that(captured.out, eq="")
        tm.that(captured.err.count("domain failure"), eq=1)
        terminal = [
            record for record in records if record.level == c.LogLevel.CRITICAL.lower()
        ]
        tm.that(len(terminal), eq=1)
        tm.that(terminal[0].message, eq="domain failure")

    def test_success_exits_with_success_code(self) -> None:
        """A valid invocation exits zero without a terminal failure event."""
        records: list[p.LoggingRecord] = []
        tm.that(self._run(["--folder", "x"], records), eq=c.Cli.EXIT_CODE_SUCCESS)
        tm.that(
            [
                record
                for record in records
                if record.level == c.LogLevel.CRITICAL.lower()
            ],
            eq=[],
        )
