"""Prompt fixtures for FLEXT CLI tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
from collections.abc import Callable

import pytest

from flext_cli import services
import tests
from tests import p
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence



def _scripted_reader(
    values: Sequence[str],
    error: Exception | None,
) -> Callable[[str], str]:
    """Build an input port that replays ``values`` or raises ``error``.

    Returns:
        The resulting ``Callable[[str], str]``.

    """
    values_iter = iter(values)

    def _read(_prompt: str) -> str:
        if error is not None:
            raise error
        return next(values_iter)

    return _read


@pytest.fixture
def make_prompts() -> Callable[..., p.Tests.Prompts]:
    """Provide prompt services wired to scripted input ports.

    ``inputs`` feeds the text port, ``password`` the secret port, and ``error``
    makes whichever port the operation reads raise.

    Returns:
        The resulting ``Callable[..., p.Tests.Prompts]``.

    """

    def _make(
        *,
        state: p.Cli.PromptRuntimeState | None = None,
        inputs: Sequence[str] = (),
        password: str = "",
        error: Exception | None = None,
    ) -> p.Tests.Prompts:
        prompts = services.FlextCliPrompts(
            input_reader=_scripted_reader(inputs, error),
            password_reader=_scripted_reader((password,), error),
        )
        return prompts.configure(
            tests.m.Cli.PromptRuntimeState() if state is None else state,
        )

    return _make


@pytest.fixture
def scripted_password_pair() -> Callable[[], tuple[str, str]]:
    """Provide a callable sourcing the synthetic prompt secret pair per call.

    Returns:
        The resulting ``Callable[[], tuple[str, str]]``.

    """
    return lambda: (
        os.environ.get(tests.c.Tests.PROMPT_SHORT_ENV_NAME, "short"),
        os.environ.get(
            tests.c.Tests.PROMPT_VALID_ENV_NAME, "v" + tests.c.ParserBooleanToken.ZERO * 15
        ),
    )
