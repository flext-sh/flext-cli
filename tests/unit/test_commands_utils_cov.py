"""Behavioral tests for ``u.Cli`` command messaging helpers.

Public contract under test (``flext_cli._utilities.commands`` via ``u.Cli``):

- ``commands_resolve_success_message`` returns the resolved success message
  string following the order: formatter > string value > mapping ``message``
  key > provided fallback.
- ``commands_emit_success_message`` writes JSON/array payloads verbatim and
  styles plain text with a success glyph, always terminated by a newline.
- ``commands_emit_result_error`` renders the complete failed Result state once
  on stderr, with a trailing newline and no log event.

Assertions target returned values, stdout results, and stderr diagnostics.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Iterator, MutableSequence
from io import StringIO

import pytest

from tests import c, m, p, r, t, tm, u


@c.Tests.MARK.usefixtures("synchronous_logging")
class TestsFlextCliCommands:
    """Behavioral contract for the ``u.Cli`` command messaging helpers."""

    @u.Tests.fixture
    @staticmethod
    def synchronous_logging(
        capsys: t.Tests.CaptureFixture[str],
    ) -> Iterator[None]:
        """Restore the elected provider and composition after each test."""
        original_settings = u.logging_settings()
        original_options = u.logging_options()
        u.configure_structlog(
            settings=m.StructlogOptions(async_logging=False),
            runtime_settings=original_settings.clone(async_logging=False, trace=False),
        )
        try:
            yield
        finally:
            _ = capsys.readouterr()
            u.configure_structlog(
                settings=original_options,
                runtime_settings=original_settings,
            )

    @staticmethod
    def test_formatter_result_wins_over_all_fallbacks() -> None:
        # Arrange
        """Verify that formatter result wins over all fallbacks."""

        def formatter(value: int) -> str:
            return str(value * 2)

        # Act
        resolved = u.Cli.commands_resolve_success_message(
            result_value=7,
            success_message="fallback",
            success_formatter=formatter,
        )

        # Assert
        tm.that(resolved, eq="14")

    @staticmethod
    @pytest.mark.parametrize(
        ("result_value", "expected"),
        [
            u.Tests.param("direct", "direct", id="string-value-returned"),
            u.Tests.param(
                {c.Cli.DICT_KEY_MESSAGE: "mapped"},
                "mapped",
                id="mapping-message-key",
            ),
            u.Tests.param(False, "fallback", id="bool-falls-back"),
            u.Tests.param("", "fallback", id="empty-string-falls-back"),
            u.Tests.param(
                {c.Cli.DICT_KEY_MESSAGE: ""},
                "fallback",
                id="empty-mapping-message-falls-back",
            ),
            u.Tests.param(
                {"other": "x"},
                "fallback",
                id="mapping-without-message-key-falls-back",
            ),
            u.Tests.param([1, 2, 3], "fallback", id="list-falls-back"),
            u.Tests.param(0, "fallback", id="zero-falls-back"),
        ],
    )
    def test_resolve_without_formatter_follows_value_then_fallback_order(
        result_value: t.Cli.ResultValue,
        expected: str,
    ) -> None:
        # Act
        """Verify that resolve without formatter follows value then fallback order."""
        resolved = u.Cli.commands_resolve_success_message(
            result_value=result_value,
            success_message="fallback",
            success_formatter=None,
        )

        # Assert
        tm.that(resolved, eq=expected)

    @staticmethod
    def test_resolve_returns_none_fallback_when_message_is_none() -> None:
        # Act
        """Verify that resolve returns none fallback when message is none."""
        resolved = u.Cli.commands_resolve_success_message(
            result_value=0,
            success_message=None,
            success_formatter=None,
        )

        # Assert
        tm.that(resolved, none=True)

    @staticmethod
    @pytest.mark.parametrize(
        "payload",
        [
            u.Tests.param('{"ok": true}', id="json-object"),
            u.Tests.param("[1, 2, 3]", id="json-array"),
            u.Tests.param('   {"spaced": 1}', id="leading-whitespace-json"),
        ],
    )
    def test_structured_payload_is_emitted_verbatim_with_newline(
        payload: str,
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        # Act
        """Verify that structured payload is emitted verbatim with newline."""
        u.Cli.commands_emit_success_message(payload, c.Cli.MessageTypes.SUCCESS)

        # Assert
        tm.that(capsys.readouterr().out, eq=f"{payload}\n")

    @staticmethod
    def test_plain_success_text_is_styled_and_newline_terminated(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        # Act
        """Verify that plain success text is styled and newline terminated."""
        u.Cli.commands_emit_success_message("all good", c.Cli.MessageTypes.SUCCESS)

        # Assert
        out = capsys.readouterr().out
        tm.that(out, has="all good")
        tm.that(out, ne="all good\n")
        tm.ok(out.endswith("\n"))

    @staticmethod
    def test_error_message_is_styled_and_newline_terminated(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        # Act
        """Verify that error message is styled and newline terminated."""
        u.Cli.commands_emit_result_error(r[str].fail("boom"))

        # Assert
        captured = capsys.readouterr()
        out = captured.err
        tm.that(out, has="boom")
        tm.that(out, ne="boom\n")
        tm.ok(out.endswith("\n"))
        tm.that(captured.out, eq="")

    @staticmethod
    def test_error_message_surfaces_code_without_traceback_in_normal_mode(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        # Act
        """Verify that error message surfaces code without traceback in normal mode."""
        with u.Tests.raises(FileNotFoundError) as caught:
            raise FileNotFoundError("nope")
        result = r[str].fail(
            "proposal config ausente: /x.yaml",
            error_code="missing_config",
            exception=caught.value,
        )
        u.Cli.commands_emit_result_error(result)

        # Assert
        captured = capsys.readouterr()
        out = captured.err
        tm.that(out, has="proposal config ausente: /x.yaml")
        tm.that(out, has="missing_config")
        tm.that(out, has="FileNotFoundError: nope")
        tm.ok("Traceback" not in out)
        tm.ok("stack_trace" not in out)
        tm.that(captured.out, eq="")

    @staticmethod
    @pytest.mark.parametrize(
        ("exception_type", "message"),
        [
            u.Tests.param(FileNotFoundError, "missing source.py", id="read-failure"),
            u.Tests.param(KeyboardInterrupt, "cancelled", id="interrupt"),
        ],
    )
    @pytest.mark.parametrize("trace", [False, True])
    def test_error_message_is_the_single_failure_emission(
        capsys: t.Tests.CaptureFixture[str],
        exception_type: type[BaseException],
        message: str,
        trace: bool,
    ) -> None:
        """Presentation keeps the causal chain and notes without logging an event."""
        cause = ValueError("source locator failed")
        cause.add_note("inner causal note")
        original_exception = exception_type(message)
        notes = tuple(f"outer causal note {index}" for index in range(6))
        for note in notes:
            original_exception.add_note(note)
        with u.Tests.raises(exception_type) as caught:
            try:
                raise cause
            except ValueError:
                raise original_exception from cause
        original_exception = caught.value
        saved_traceback = original_exception.__traceback__
        native_stream = StringIO()
        records: MutableSequence[p.LoggingRecord] = []

        def observe(event: p.LoggingRecord) -> None:
            records.append(event)

        u.configure_structlog(
            settings=m.StructlogOptions(
                handlers=(u.create_logging_handler(stream=native_stream),),
                observers=(observe,),
            ),
            runtime_settings=u.logging_settings().clone(
                log_level=c.LogLevel.ERROR,
                debug=False,
                trace=trace,
                async_logging=False,
            ),
        )
        result = r[str].fail(
            "source read failed",
            error_code="missing_config",
            error_data={"path": "source.py"},
            exception=original_exception,
        )
        u.Cli.commands_emit_result_error(result)

        captured = capsys.readouterr()
        tm.that(captured.out, eq="")
        tm.that(captured.err.count("source read failed"), eq=1)
        tm.that(captured.err, has="missing_config")
        tm.that(captured.err, has=f"{exception_type.__name__}: {message}")
        tm.that(captured.err, has="ValueError: source locator failed")
        tm.that(captured.err.count("inner causal note"), eq=1)
        for note in notes:
            tm.that(captured.err.count(note), eq=1)
        tm.that("Traceback" in captured.err, eq=trace)
        tm.that(
            "test_error_message_is_the_single_failure_emission" in captured.err,
            eq=trace,
        )
        tm.that(len(records), eq=0)
        tm.that(native_stream.getvalue(), eq="")
        tm.ok(result.exception is original_exception)
        tm.ok(original_exception.__cause__ is cause)
        tm.ok(original_exception.__traceback__ is saved_traceback)
        tm.that(result.error_data, eq={"path": "source.py"})

    @staticmethod
    def test_logging_emits_a_native_message_without_changing_control_flow(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """A warning message uses the elected native sink and returns success."""
        u.configure_structlog(
            settings=u.logging_options(),
            runtime_settings=u.logging_settings().clone(log_level=c.LogLevel.WARNING),
        )
        emitted = u.Cli.logging(
            "optional detail unavailable",
            level=c.LogLevel.WARNING,
            message="caller message",
        )
        tm.that(tm.ok(emitted), eq=True)
        captured = capsys.readouterr()
        tm.that(captured.out, eq="")
        tm.that(captured.err.count("optional detail unavailable"), eq=1)
        tm.that(captured.err, has="caller message")

    @staticmethod
    @pytest.mark.parametrize(
        ("level", "expected_level"),
        [
            u.Tests.param(c.LogLevel.WARNING, "warning", id="warning"),
            u.Tests.param(c.LogLevel.ERROR, "error", id="error"),
            u.Tests.param("FATAL", "critical", id="native-fatal-alias"),
        ],
    )
    @pytest.mark.parametrize("with_cause", [False, True])
    def test_logging_preserves_one_causal_failure_event(
        level: str,
        expected_level: str,
        with_cause: bool,
    ) -> None:
        """Native logging retains every failure field without aborting or recovery."""
        cause = OSError("source unavailable")
        original = ValueError("source rejected")
        notes = tuple(f"causal note {index}" for index in range(6))
        for note in notes:
            original.add_note(note)
        with u.Tests.raises(ValueError) as caught:
            raise original from cause
        original = caught.value
        saved_traceback = original.__traceback__
        native_stream = StringIO()
        records: MutableSequence[p.LoggingRecord] = []
        u.configure_structlog(
            settings=m.StructlogOptions(
                async_logging=False,
                handlers=(u.create_logging_handler(stream=native_stream),),
                observers=(records.append,),
            ),
            runtime_settings=u.logging_settings().clone(
                log_level=c.LogLevel.WARNING,
                trace=False,
                async_logging=False,
            ),
        )
        failure = r[str].fail(
            "source read failed",
            error_code="source_unavailable",
            error_data={"exit_code": 7, "timed_out": False, "signal": None},
            exception=original if with_cause else None,
        )
        extra_exception = OSError("caller traceback")
        tm.that(
            tm.ok(
                u.Cli.logging(
                    failure,
                    level=level,
                    operation="source_read",
                    exception=RuntimeError("caller exception"),
                    error_code="caller_code",
                    error_data={"caller": 7},
                    exception_notes=("caller note",),
                    exc_info=(OSError, extra_exception, None),
                    message="caller message",
                    caller_context={"custom": "caller value"},
                ),
            ),
            eq=True,
        )
        tm.that(len(records), eq=1)
        record = records[0]
        tm.that(record.message, eq="source read failed")
        tm.that(record.level, eq=expected_level)
        tm.that(record.context["operation"], eq="source_read")
        tm.that(record.context["error_code"], eq=failure.error_code)
        tm.that(record.context["error_data"], eq=failure.error_data)
        tm.that(record.context["exception_notes"], eq=list(notes) if with_cause else [])
        tm.that(
            record.context["caller_context"],
            eq={
                "exception": "caller exception",
                "error_code": "caller_code",
                "error_data": {"caller": 7},
                "exception_notes": ["caller note"],
                "exc_info": "OSError: caller traceback\n",
                "message": "caller message",
                "caller_context": {"custom": "caller value"},
            },
        )
        tm.ok(failure.exception is (original if with_cause else None))
        tm.ok(record.exception is failure.exception)
        tm.ok(original.__cause__ is cause)
        tm.ok(original.__traceback__ is saved_traceback)
        tm.ok(failure.failure)
        tm.that(len(native_stream.getvalue().splitlines()), eq=1)
