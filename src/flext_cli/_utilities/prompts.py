"""Prompt helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence
from typing import TYPE_CHECKING

from flext_core import r

import flext_cli
from flext_cli import p

if TYPE_CHECKING:
    from collections.abc import Sequence


class FlextCliUtilitiesPrompts:
    """Pure prompt formatting and validation helpers."""

    @staticmethod
    def prompts_confirmation_text(message: str, *, default: bool) -> str:
        """Build one standardized confirmation prompt message.

        Returns:
            The resulting ``str``.

        """
        return (
            f"{message}{flext_cli.c.Cli.PROMPT_CONFIRM_YES}"
            if default
            else f"{message}{flext_cli.c.Cli.PROMPT_CONFIRM_NO}"
        )

    @staticmethod
    def prompts_display_message(message: str, default: str) -> str:
        """Build prompt display message with optional default marker.

        Returns:
            The resulting ``str``.

        """
        if default:
            return (
                f"{message}{flext_cli.c.Cli.PROMPT_DEFAULT_FMT.format(default=default)}"
            )
        return message

    @staticmethod
    def prompts_effective_text(raw_input: str, default: str) -> str:
        """Normalize one raw input text to one effective prompt value.

        Returns:
            The resulting ``str``.

        """
        trimmed = raw_input.strip()
        return trimmed or default

    @staticmethod
    def prompts_parse_confirmation(text: str, *, default: bool) -> bool | None:
        """Parse one confirmation input text into yes/no/default/invalid.

        Returns:
            The resulting ``bool | None``.

        """
        normalized = text.strip().lower()
        if not normalized:
            return default
        if normalized in flext_cli.c.Cli.PROMPT_YES_VALUES:
            return True
        if normalized in flext_cli.c.Cli.PROMPT_NO_VALUES:
            return False
        return None

    @staticmethod
    def prompts_choice_result(
        *,
        interactive: bool,
        choices: Sequence[str],
        default: str | None,
    ) -> p.Result[str]:
        """Validate one choice prompt contract and return one canonical result.

        Returns:
            The resulting ``p.Result[str]``.

        """
        result: p.Result[str]
        if not choices:
            result = r[str].fail(flext_cli.c.Cli.ERR_NO_CHOICES)
        elif not interactive:
            if default and default in choices:
                result = r[str].ok(default)
            else:
                result = r[str].fail(flext_cli.c.Cli.ERR_INTERACTIVE_CHOICE_DISABLED)
        elif default is None:
            result = r[str].fail(
                flext_cli.c.Cli.ERR_CHOICE_REQUIRED_FMT.format(
                    choices=", ".join(choices)
                ),
            )
        elif default not in choices:
            result = r[str].fail(
                flext_cli.c.Cli.ERR_INVALID_CHOICE_FMT.format(choice=default)
            )
        else:
            result = r[str].ok(default)
        return result

    @staticmethod
    def prompts_password_result(password: str, *, min_length: int) -> p.Result[str]:
        """Validate one password length contract.

        Returns:
            The resulting ``p.Result[str]``.

        """
        if len(password) < min_length:
            return r[str].fail(
                flext_cli.c.Cli.ERR_TOO_SHORT_FMT.format(min_length=min_length),
            )
        return r[str].ok(password)


__all__: MutableSequence[str] = ["FlextCliUtilitiesPrompts"]
