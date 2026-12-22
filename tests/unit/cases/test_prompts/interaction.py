"""Behavioral tests for the prompts service.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

import tests
from tests import c, p

if TYPE_CHECKING:
    from collections.abc import Callable


class TestsFlextCliPromptsInteraction:
    """Covers prompt, confirm and password interaction."""

    @staticmethod
    def test_execute_success(
        make_prompts: Callable[..., p.Tests.Prompts],
    ) -> None:
        """Verify that execute success."""
        prompts = make_prompts(state=tests.m.Cli.PromptRuntimeState(interactive=False))
        result = prompts.execute()
        tests.tm.ok(result)
        tests.tm.that(result.value.status, eq=c.Cli.ServiceStatus.OPERATIONAL)
        tests.tm.that(result.value.service, eq=c.Cli.FLEXT_CLI)

    @staticmethod
    def test_prompt_returns_default_in_quiet_and_non_interactive_modes(
        make_prompts: Callable[..., p.Tests.Prompts],
    ) -> None:
        """Verify that prompt returns default in quiet and non interactive modes."""
        quiet_prompts = make_prompts(state=tests.m.Cli.PromptRuntimeState(quiet=True))
        tests.tm.that(
            quiet_prompts.prompt("Enter value", default="default").value,
            eq="default",
        )
        non_interactive_prompts = make_prompts(
            state=tests.m.Cli.PromptRuntimeState(interactive=False)
        )
        tests.tm.that(
            non_interactive_prompts.prompt("Enter value", default="fallback").value,
            eq="fallback",
        )

    @staticmethod
    def test_prompt_reads_input_and_uses_default_for_empty_text(
        make_prompts: Callable[..., p.Tests.Prompts],
    ) -> None:
        """Verify that prompt reads input and uses default for empty text."""
        prompts = make_prompts(inputs=[" typed ", ""])
        typed_result = prompts.prompt("Enter value")
        tests.tm.ok(typed_result, eq="typed")
        default_result = prompts.prompt("Enter value", default="default")
        tests.tm.ok(default_result, eq="default")

    @staticmethod
    def test_confirm_returns_defaults_when_not_interactive(
        make_prompts: Callable[..., p.Tests.Prompts],
    ) -> None:
        """Verify that confirm returns defaults when not interactive."""
        quiet_prompts = make_prompts(state=tests.m.Cli.PromptRuntimeState(quiet=True))
        tests.tm.ok(quiet_prompts.confirm("Continue?", default=True).value)
        non_interactive_prompts = make_prompts(
            state=tests.m.Cli.PromptRuntimeState(interactive=False)
        )
        tests.tm.that(
            non_interactive_prompts.confirm("Continue?", default=False).value,
            eq=False,
        )

    @staticmethod
    def test_confirm_accepts_yes_no_default_and_invalid_retry(
        make_prompts: Callable[..., p.Tests.Prompts],
    ) -> None:
        """Verify that confirm accepts yes no default and invalid retry."""
        prompts = make_prompts(inputs=["", "y", "n", "maybe", c.ParserBooleanToken.YES])
        tests.tm.ok(prompts.confirm("Continue?", default=True).value)
        tests.tm.ok(prompts.confirm("Continue?", default=False).value)
        tests.tm.fail(prompts.confirm("Continue?", default=True).value)
        retry_result = prompts.confirm("Continue?", default=False)
        tests.tm.ok(retry_result)
        tests.tm.ok(retry_result.value)

    @staticmethod
    @pytest.mark.parametrize(
        ("error", "expected"),
        [
            (KeyboardInterrupt(), c.Cli.ERR_USER_CANCELLED_CONFIRMATION),
            (EOFError(), c.Cli.ERR_INPUT_STREAM_ENDED),
        ],
    )
    def test_confirm_handles_failures(
        make_prompts: Callable[..., p.Tests.Prompts],
        error: Exception,
        expected: str,
    ) -> None:
        """Verify that confirm handles failures."""
        prompts = make_prompts(error=error)
        result = prompts.confirm("Continue?", default=False)
        tests.tm.fail(result, has=expected)

    @staticmethod
    def test_prompt_password_paths(
        make_prompts: Callable[..., p.Tests.Prompts],
        scripted_password_pair: Callable[[], tuple[str, str]],
    ) -> None:
        """Verify that prompt password paths."""
        short_secret, valid_secret = scripted_password_pair()
        tests.tm.fail(
            make_prompts(
                state=tests.m.Cli.PromptRuntimeState(interactive=False)
            ).prompt_password("Password:"),
            has=c.Cli.ERR_INTERACTIVE_MODE_DISABLED,
        )
        short_prompts = make_prompts(password=short_secret)
        short_result = short_prompts.prompt_password("Password:", min_length=8)
        tests.tm.fail(short_result)
        valid_prompts = make_prompts(password=valid_secret)
        valid_result = valid_prompts.prompt_password("Password:", min_length=8)
        tests.tm.ok(valid_result, eq=valid_secret)


__all__: list[str] = ["TestsFlextCliPromptsInteraction"]
