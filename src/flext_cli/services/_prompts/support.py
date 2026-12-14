"""Prompt service support primitives.

Input-port failures are not caught here: the reader's exception escapes the
prompt method with its cause. Only declared prompt outcomes return ``r``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import getpass
from typing import TYPE_CHECKING, Annotated

import flext_cli
from flext_cli import m, p, s, t

if TYPE_CHECKING:
    from typing import Self


class FlextCliServicesPromptsSupport(s[p.Cli.RuntimeStatus]):
    """Support owner for prompt runtime state, logging, and input readers."""

    class FlextCliPromptInputReaderDefault:
        """Resolve the built-in input reader without storing a method descriptor."""

        def __call__(self, prompt: str) -> str:
            return input(prompt)

    class PromptPasswordReaderDefault:
        """Resolve the password reader without storing a method descriptor."""

        def __call__(self, prompt: str) -> str:
            return getpass.getpass(prompt)

    state: Annotated[
        m.Cli.PromptRuntimeState,
        m.Field(description="Prompt runtime state for interaction behavior."),
    ] = m.Field(default_factory=m.Cli.PromptRuntimeState, validate_default=True)

    input_reader: Annotated[
        t.SkipJsonSchema[t.Cli.PromptTextReader],
        m.Field(
            description=(
                "Text input port; reads the process stdin unless the embedding "
                "application injects its own source."
            ),
            exclude=True,
        ),
    ] = m.Field(default_factory=FlextCliPromptInputReaderDefault, validate_default=True)

    password_reader: Annotated[
        t.SkipJsonSchema[t.Cli.PromptTextReader],
        m.Field(
            description=(
                "Secret input port; reads the terminal without echo unless the "
                "embedding application injects its own source."
            ),
            exclude=True,
        ),
    ] = m.Field(default_factory=PromptPasswordReaderDefault, validate_default=True)

    def configure(self, state: p.Cli.PromptRuntimeState) -> Self:
        """Replace prompt runtime state using the canonical CLI model.

        Returns:
            The resulting ``Self``.

        """
        self.state = m.Cli.PromptRuntimeState.model_validate(
            state, from_attributes=True
        )
        return self

    @staticmethod
    def _is_test_env() -> bool:
        """Whether prompt logging must use test-safe behavior.

        Delegates to the canonical ``u.Cli.cli_test_env`` utility — settings
        stay pure flat data (§2.6), detection logic lives in the utilities
        layer, never reimplemented here.

        Returns:
            The resulting ``bool``.

        """
        return flext_cli.u.Cli.cli_test_env(flext_cli.settings)

    def _log(self, log_level: str, message: str, **context: p.LogValue) -> None:
        match log_level:
            case flext_cli.c.LogLevel.DEBUG:
                self.logger.debug(message, **context)
            case flext_cli.c.LogLevel.ERROR:
                self.logger.error(message, **context)
            case flext_cli.c.LogLevel.WARNING:
                self.logger.warning(message, **context)
            case _:
                self.logger.info(message, **context)

    def _read_confirmation_input(
        self,
        message: str,
        prompt_text: str,
        *,
        default: bool,
    ) -> p.Result[bool]:
        while True:
            input_text = self.input_reader(prompt_text)
            parsed = flext_cli.u.Cli.prompts_parse_confirmation(
                input_text, default=default
            )
            if parsed is not None:
                return flext_cli.r[bool].ok(parsed)
            self._log(
                flext_cli.c.LogLevel.WARNING,
                flext_cli.c.Cli.ERR_INVALID_CONFIRM_INPUT,
                operation="confirm",
                prompt_message=message,
                user_input=input_text,
                consequence="Prompting again",
            )


__all__: list[str] = ["FlextCliServicesPromptsSupport"]
