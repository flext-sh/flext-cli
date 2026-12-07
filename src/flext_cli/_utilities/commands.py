"""CLI command helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
import traceback
from collections.abc import MutableSequence
from typing import TYPE_CHECKING

from flext_core import r, u

from flext_cli import c, t
from flext_cli._utilities import FlextCliUtilitiesOutput

if TYPE_CHECKING:
    from flext_cli import p


class FlextCliUtilitiesCommands:
    """Helpers for result-command messaging in the public Typer DSL."""

    @staticmethod
    def commands_resolve_success_message[TResult: t.JsonPayload](
        *,
        result_value: TResult,
        success_message: str | None,
        success_formatter: t.Cli.SuccessMessageFormatter[TResult] | None,
    ) -> str | None:
        """Resolve success message using formatter/value fallback order.

        The explicit formatter wins; otherwise a message key or string payload
        supplies the text, and the configured message is the final fallback.

        Args:
            result_value: Command result value inspected for embedded text.
            success_message: Configured fallback message when the value carries none.
            success_formatter: Optional formatter applied to the result value first.

        Returns:
            The resolved success message, or None when no source supplies one.

        """
        if success_formatter is not None:
            formatted: str = success_formatter(result_value)
            return formatted
        normalized_value: t.JsonValue = u.normalize_to_json_value(result_value)
        match normalized_value:
            case {c.Cli.DICT_KEY_MESSAGE: str() as candidate} if candidate:
                return candidate
            case str() as candidate if candidate:
                return candidate
            case _:
                return success_message

    @staticmethod
    def commands_emit_success_message(
        message: str,
        success_type: c.Cli.MessageTypes,
    ) -> None:
        """Emit success output as raw payload or styled CLI message.

        JSON-shaped payloads print verbatim; every other message renders
        through the canonical styled message payload.

        Args:
            message: Success text or raw JSON payload to emit.
            success_type: Canonical message style for non-JSON messages.

        """
        rendered = (
            message
            if message.lstrip().startswith(("{", "["))
            else FlextCliUtilitiesOutput.output_message_payload(message, success_type)[
                0
            ]
        )
        FlextCliUtilitiesOutput.emit_raw(f"{rendered}\n")

    @staticmethod
    def commands_emit_failure_cause[TResult](
        result: p.Result[TResult],
    ) -> None:
        """Render rejected-input diagnostics without contaminating result stdout."""
        error = r.require_error(result)
        FlextCliUtilitiesOutput.emit_raw(
            "{}\n".format(
                FlextCliUtilitiesOutput.output_message_payload(
                    error,
                    c.Cli.MessageTypes.ERROR,
                )[0],
            ),
            error=True,
        )

    @staticmethod
    def commands_emit_result_error[TResult](
        result: p.Result[TResult],
    ) -> None:
        """Render one failed Result once on stderr as the CLI failure message.

        The styled message is the CLI's failure output (the exit-code
        contract's "failure message"); causal messages, notes and code follow.
        Core's elected trace setting controls stack frames. This boundary emits
        no log event; the service or CLI owning recovery or termination selects one.

        Args:
            result: Failed result whose error is rendered.

        """
        # NOTE (multi-agent): keep the canonical Result intact through every
        # service layer; only this outer CLI boundary exposes its failure state.
        error = r.require_error(result)
        FlextCliUtilitiesOutput.emit_raw(
            "{}\n".format(
                FlextCliUtilitiesOutput.output_message_payload(
                    error,
                    c.Cli.MessageTypes.ERROR,
                )[0],
            ),
            error=True,
        )
        if result.exception is not None:
            FlextCliUtilitiesOutput.emit_raw(
                "".join(
                    traceback.format_exception(
                        result.exception,
                        limit=None if u.logging_settings().trace else 0,
                    ),
                ),
                error=True,
            )
        if result.error_code:
            FlextCliUtilitiesOutput.emit_raw(f"   [{result.error_code}]\n", error=True)

    @staticmethod
    def logging(
        event: str | p.FailureLike,
        *,
        level: str = c.LogLevel.INFO,
        **context: p.LogValue,
    ) -> p.LogResult:
        """Emit one CLI diagnostic through Core's elected logging composition.

        A failed Result retains its cause, code, data and all exception notes.
        The caller owns recovery and termination; native FATAL maps to CRITICAL
        without terminating the process. Presentation remains independent.
        Context fields that collide with the event message or failed Result
        metadata are retained under ``caller_context`` in the emitted event.

        Args:
            event: Message or failed Result to emit without changing its state.
            level: Native severity selected by the service or CLI owner.
            **context: Additional structured event context.

        Returns:
            Core's native logging result.

        """
        reserved = ("message", "caller_context")
        failure_fields: dict[str, p.LogValue] = {}
        if isinstance(event, str):
            message = event
        else:
            message = r.require_error(event)
            notes: tuple[str, ...] = tuple(getattr(event.exception, "__notes__", ()))
            failure_fields = {
                "exception": event.exception,
                "error_code": event.error_code,
                "error_data": event.error_data,
                "exception_notes": notes,
            }
            reserved += ("exc_info", *failure_fields)
        collisions = {key: context.pop(key) for key in reserved if key in context}
        exc_info = collisions.get("exc_info")
        if (
            isinstance(exc_info, tuple)
            and len(exc_info) == len(sys.exc_info())
            and isinstance(exc_info[1], BaseException)
        ):
            saved = u.resolve_logging_exception_info(exc_info)
            if saved is not None:
                collisions["exc_info"] = "".join(
                    traceback.format_exception(
                        *saved,
                        limit=None if u.logging_settings().trace else 0,
                    ),
                )
        if collisions:
            context["caller_context"] = u.to_container_context(collisions)
        context.update(failure_fields)
        return u.log(message, level=level, **context)


__all__: MutableSequence[str] = ["FlextCliUtilitiesCommands"]
