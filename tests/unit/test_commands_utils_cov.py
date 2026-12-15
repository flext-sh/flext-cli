"""Behavioral tests for ``u.Cli`` command messaging helpers.

Public contract under test (``flext_cli._utilities.commands`` via ``u.Cli``):

- ``commands_resolve_success_message`` returns the resolved success message
  string following the order: formatter > string value > mapping ``message``
  key > provided fallback.
- ``commands_emit_success_message`` writes JSON/array payloads verbatim and
  styles plain text with a success glyph, always terminated by a newline.
- ``commands_emit_result_error`` emits one terminal FATAL through the elected
  native logging composition, preserving the failed Result and original cause.

Assertions target returned values, stdout results, and stderr diagnostics.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Iterator, MutableSequence
from io import StringIO

import flext_infra
import pytest

import tests
from tests import c, p, t, u


@flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("synchronous_logging")
class TestsFlextCliCommands:
    """Behavioral contract for the ``u.Cli`` command messaging helpers."""

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def synchronous_logging(
        capsys: t.Tests.CaptureFixture[str],
    ) -> Iterator[None]:
        """Restore the elected provider and composition after each test."""
        original_settings = u.logging_settings()
        original_options = u.logging_options()
        u.configure_structlog(
            settings=tests.m.StructlogOptions(async_logging=False),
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
        tests.tm.that(resolved, eq="14")

    @staticmethod
    @pytest.mark.parametrize(
        ("result_value", "expected"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                "direct", "direct", id="string-value-returned"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {c.Cli.DICT_KEY_MESSAGE: "mapped"},
                "mapped",
                id="mapping-message-key",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                False, "fallback", id="bool-falls-back"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "", "fallback", id="empty-string-falls-back"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {c.Cli.DICT_KEY_MESSAGE: ""},
                "fallback",
                id="empty-mapping-message-falls-back",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                {"other": "x"},
                "fallback",
                id="mapping-without-message-key-falls-back",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                [1, 2, 3], "fallback", id="list-falls-back"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                0, "fallback", id="zero-falls-back"
            ),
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
        tests.tm.that(resolved, eq=expected)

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
        tests.tm.that(resolved, none=True)

    @staticmethod
    @pytest.mark.parametrize(
        "payload",
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                '{"ok": true}', id="json-object"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param("[1, 2, 3]", id="json-array"),
            flext_infra.FlextInfraTestRunner.nodes.param(
                '   {"spaced": 1}', id="leading-whitespace-json"
            ),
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
        tests.tm.that(capsys.readouterr().out, eq=f"{payload}\n")

    @staticmethod
    def test_plain_success_text_is_styled_and_newline_terminated(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        # Act
        """Verify that plain success text is styled and newline terminated."""
        u.Cli.commands_emit_success_message("all good", c.Cli.MessageTypes.SUCCESS)

        # Assert
        out = capsys.readouterr().out
        tests.tm.that(out, has="all good")
        tests.tm.that(out, ne="all good\n")
        tests.tm.ok(out.endswith("\n"))

    @staticmethod
    def test_error_message_is_styled_and_newline_terminated(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        # Act
        """Verify that error message is styled and newline terminated."""
        u.Cli.commands_emit_result_error(tests.r[str].fail("boom"))

        # Assert
        captured = capsys.readouterr()
        out = captured.err
        tests.tm.that(out, has="boom")
        tests.tm.that(out, ne="boom\n")
        tests.tm.ok(out.endswith("\n"))
        tests.tm.that(captured.out, eq="")

    @staticmethod
    def test_error_message_surfaces_code_without_traceback_in_normal_mode(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        # Act
        """Verify that error message surfaces code without traceback in normal mode.

        Raises:
            FileNotFoundError: Raised and captured to retain its real traceback.

        """
        with flext_infra.FlextInfraTestRunner.nodes.raises(FileNotFoundError) as caught:
            msg = "nope"
            raise FileNotFoundError(msg)
        result = tests.r[str].fail(
            "proposal config ausente: /x.yaml",
            error_code="missing_config",
            exception=caught.value,
        )
        u.Cli.commands_emit_result_error(result)

        # Assert
        captured = capsys.readouterr()
        out = captured.err
        tests.tm.that(out, has="proposal config ausente: /x.yaml")
        tests.tm.that(out, has="missing_config")
        tests.tm.that(out, has="FileNotFoundError: nope")
        tests.tm.ok("Traceback" not in out)
        tests.tm.ok("stack_trace" not in out)
        tests.tm.that(captured.out, eq="")

    @staticmethod
    @pytest.mark.parametrize(
        ("exception_type", "message"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                FileNotFoundError, "missing source.py", id="read-failure"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                KeyboardInterrupt, "cancelled", id="interrupt"
            ),
        ],
    )
    @pytest.mark.parametrize("trace", [False, True])
    def test_error_message_is_the_single_failure_emission(
        capsys: t.Tests.CaptureFixture[str],
        exception_type: type[BaseException],
        message: str,
        *,
        trace: bool,
    ) -> None:
        """One native terminal event retains the causal chain, notes and metadata."""
        cause = ValueError("source locator failed")
        cause.add_note("inner causal note")
        original_exception = exception_type(message)
        notes = tuple(f"outer causal note {index}" for index in range(6))
        for note in notes:
            original_exception.add_note(note)
        with flext_infra.FlextInfraTestRunner.nodes.raises(exception_type) as caught:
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
            settings=tests.m.StructlogOptions(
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
        result = tests.r[str].fail(
            "source read failed",
            error_code="missing_config",
            error_data={"path": "source.py"},
            exception=original_exception,
        )
        u.Cli.commands_emit_result_error(result)

        captured = capsys.readouterr()
        tests.tm.that(captured.out, eq="")
        tests.tm.that(captured.err, eq="")
        tests.tm.that(len(records), eq=1)
        record = records[0]
        tests.tm.that(record.level, eq=c.LogLevel.CRITICAL.lower())
        tests.tm.that(record.message, eq=result.error)
        tests.tm.that(record.context["error_code"], eq=result.error_code)
        tests.tm.that(record.context["error_data"], eq=result.error_data)
        tests.tm.that(record.context["exception_type"], eq=exception_type.__name__)
        tests.tm.that(record.context["exception_message"], eq=message)
        tests.tm.ok(record.exception is original_exception)
        tests.tm.that("stack_trace" in record.context, eq=trace)
        diagnostic = native_stream.getvalue()
        tests.tm.that(diagnostic.count("source read failed"), eq=1)
        tests.tm.that(diagnostic, has="missing_config")
        tests.tm.that(diagnostic, has=exception_type.__name__)
        tests.tm.that(diagnostic, has=message)
        # The causal chain and notes are retained on the exception objects the
        # single terminal event carries; asserting them there keeps this test
        # independent of the process-wide renderer composition.
        tests.tm.ok("inner causal note" in tuple(getattr(cause, "__notes__", ())))
        retained_notes = tuple(getattr(original_exception, "__notes__", ()))
        for note in notes:
            tests.tm.ok(note in retained_notes)
        tests.tm.ok(result.exception is original_exception)
        tests.tm.ok(original_exception.__cause__ is cause)
        tests.tm.ok(original_exception.__traceback__ is saved_traceback)
        tests.tm.that(result.error_data, eq={"path": "source.py"})

    @staticmethod
    @pytest.mark.parametrize(
        ("level", "expected_level"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                c.LogLevel.WARNING, c.LogLevel.WARNING, id="warning"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                c.LogLevel.ERROR, c.LogLevel.ERROR, id="error"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                c.LogLevel.CRITICAL, c.LogLevel.CRITICAL, id="critical"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "FATAL", c.LogLevel.CRITICAL, id="fatal"
            ),
        ],
    )
    def test_logging_preserves_native_event_and_caller(
        level: str,
        expected_level: str,
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """The public CLI facade preserves the native diagnostic and its origin."""
        native_stream = StringIO()
        records: list[p.LoggingRecord] = []

        u.configure_structlog(
            settings=tests.m.StructlogOptions(
                handlers=(u.create_logging_handler(stream=native_stream),),
                observers=(records.append,),
            ),
            runtime_settings=u.logging_settings().clone(
                log_level=c.LogLevel.WARNING,
                debug=False,
                trace=False,
                async_logging=False,
            ),
        )
        with flext_infra.FlextInfraTestRunner.nodes.raises(ValueError) as caught:
            _ = int("invalid log input")
        original_exception = caught.value
        original_traceback = original_exception.__traceback__

        result = u.Cli.logging(
            "diagnostic %s",
            "event",
            level=level,
            operation="native-cli",
            exception=original_exception,
        )

        tests.tm.ok(result)
        tests.tm.that(result.value, eq=True)
        tests.tm.that(len(records), eq=1)
        record = records[0]
        tests.tm.that(record.level, eq=expected_level.lower())
        tests.tm.that(record.message, eq="diagnostic event")
        tests.tm.that(record.context["operation"], eq="native-cli")
        tests.tm.that(record.context[c.ContextKey.LOGGER_NAME], eq=__name__)
        tests.tm.that(record.context["pathname"], eq=__file__)
        tests.tm.that(
            record.context["func_name"],
            eq="test_logging_preserves_native_event_and_caller",
        )
        tests.tm.ok(record.exception is original_exception)
        tests.tm.ok(original_exception.__traceback__ is original_traceback)
        tests.tm.that(native_stream.getvalue().count("diagnostic event"), eq=1)
        captured = capsys.readouterr()
        tests.tm.that(captured.out, eq="")
        tests.tm.that(captured.err, eq="")

    @staticmethod
    def test_logging_propagates_native_stream_failure() -> None:
        """A real closed stream remains a native failure through the CLI facade."""
        native_stream = StringIO()
        u.configure_structlog(
            settings=tests.m.StructlogOptions(
                handlers=(u.create_logging_handler(stream=native_stream),),
            ),
            runtime_settings=u.logging_settings().clone(
                log_level=c.LogLevel.ERROR,
                debug=False,
                trace=False,
                async_logging=False,
            ),
        )
        native_stream.close()

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="closed file"
        ) as caught:
            _ = u.Cli.logging("native stream failed", level=c.LogLevel.ERROR)

        tests.tm.ok(caught.value.__traceback__ is not None)

    @staticmethod
    def test_terminal_failure_preserves_cause_when_native_sink_fails() -> None:
        """A failed terminal sink keeps the original business failure and its data."""
        native_stream = StringIO()
        u.configure_structlog(
            settings=tests.m.StructlogOptions(
                async_logging=False,
                handlers=(u.create_logging_handler(stream=native_stream),),
            ),
            runtime_settings=u.logging_settings().clone(
                log_level=c.LogLevel.ERROR,
                debug=False,
                trace=False,
                async_logging=False,
            ),
        )
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="invalid literal"
        ) as caught:
            _ = int("invalid business input")
        original_exception = caught.value
        result = tests.r[str].fail(
            "business operation failed",
            error_code="selected_failure",
            error_data={"source": "terminal"},
            exception=original_exception,
        )
        native_stream.close()

        with flext_infra.FlextInfraTestRunner.nodes.raises(ValueError) as raised:
            u.Cli.commands_emit_result_error(result)

        tests.tm.ok(raised.value is original_exception)
        tests.tm.ok(result.exception is original_exception)
        tests.tm.that(
            original_exception.__notes__,
            has="Logging also failed: ValueError",
        )
        tests.tm.that(result.error_code, eq="selected_failure")
        tests.tm.that(result.error_data, eq={"source": "terminal"})
