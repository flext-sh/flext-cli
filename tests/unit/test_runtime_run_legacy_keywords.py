"""Deprecated ``u.Cli.run`` keywords keep the previous ``run`` behavior.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import ClassVar

import pytest

from tests import c, m, p, tm, u

type Runner = Callable[..., p.Result[p.Cli.CommandOutput]]


class TestsFlextCliRuntimeRunLegacyKeywords:
    """Legacy keywords fill the request; refused combinations fail typed."""

    # The static ``@deprecated`` overload reports every legacy call site; the
    # contract under test is the runtime mapping, so the entry points are bound
    # without their overload sets.
    legacy_run: ClassVar[Runner] = u.Cli.run

    @classmethod
    def _assert_refused(cls, result: p.Result[p.Cli.CommandOutput]) -> None:
        tm.fail(result)
        tm.that(result.error_code, eq=c.Cli.ERROR_CODE_RUN_LEGACY_KEYWORDS)
        tm.not_none(result.error_data)

    @classmethod
    def test_timeout_stops_the_child(cls) -> None:
        """``timeout`` maps to ``RunRequest.timeout`` and bounds the child."""
        result = cls.legacy_run(["sleep", "30"], timeout=1)
        tm.fail(result)
        data = tm.not_none(result.error_data)
        tm.that(data[c.Cli.PROCESS_TIMED_OUT_KEY], eq=True)

    @classmethod
    def test_cwd_selects_the_working_directory(cls, tmp_path: Path) -> None:
        """``cwd`` maps to ``RunRequest.cwd``."""
        result = cls.legacy_run(["pwd"], cwd=tmp_path)
        tm.ok(result)
        tm.that(Path(result.value.stdout.strip()).resolve(), eq=tmp_path.resolve())

    @classmethod
    def test_exit_is_checked_like_the_previous_run(cls) -> None:
        """A non-zero child fails with the process-exit code, as before."""
        result = cls.legacy_run(["false"])
        tm.fail(result)
        tm.that(result.error_code, eq=c.Cli.ERROR_CODE_PROCESS_EXIT)

    @classmethod
    def test_capture_false_matches_run_live(cls) -> None:
        """``capture=False`` equals ``run_live`` (its fix: ``INHERIT`` request)."""
        command = ["echo", "legacy-out"]
        inherited = cls.legacy_run(command, capture=False)
        live = u.Cli.run(
            command,
            m.Cli.RunRequest(output=c.Cli.ProcessOutputMode.INHERIT),
        )
        tm.ok(inherited)
        tm.ok(live)
        tm.that(inherited.value.stdout, eq="")
        tm.that(inherited.value.stdout, eq=live.value.stdout)
        tm.that(inherited.value.outcome, eq=live.value.outcome)
        captured = cls.legacy_run(command, capture=True)
        tm.ok(captured)
        tm.that(captured.value.stdout, has="legacy-out")

    @classmethod
    def test_options_fill_the_request(cls) -> None:
        """``options`` fill the request when no request is given."""
        result = cls.legacy_run(
            ["env"],
            options=m.Cli.ProcessOptions(env={"FLEXT_LEGACY_KEY": "from-options"}),
        )
        tm.ok(result)
        tm.that(result.value.stdout, has="FLEXT_LEGACY_KEY=from-options")

    @classmethod
    def test_unknown_keyword_fails_typed(cls) -> None:
        """A key outside the previous signature is refused, never accepted."""
        cls._assert_refused(cls.legacy_run(["echo", "x"], check=False))

    @classmethod
    @pytest.mark.parametrize(
        "keywords",
        [
            {"timeout": 5},
            {"capture": False},
            {"timeout": None},
            {"options": m.Cli.ProcessOptions()},
        ],
        ids=["timeout", "capture-false", "none-valued", "options"],
    )
    def test_keyword_with_request_fails_typed(cls, keywords: dict[str, object]) -> None:
        """Any legacy key next to a request fails, even when ``None``."""
        cls._assert_refused(
            cls.legacy_run(["echo", "x"], m.Cli.RunRequest(), **keywords),
        )
