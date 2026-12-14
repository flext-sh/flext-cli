"""Prompt helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence
from typing import TYPE_CHECKING

from flext_core import r

import flext_cli

if TYPE_CHECKING:
    from flext_cli import p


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
