"""Behavioral tests for the CLI utilities public contract (``u`` / ``u.Cli``).

Exercises only the observable contract of the utility helpers:
- ``u.process`` — item processing with predicate filtering and fail-loud
  first-failure propagation.
- ``u.Cli.validate_not_empty`` — emptiness validation returning ``r[bool]``.
- ``u.Cli.project_names_from_values`` / ``project_numbers_from_values`` —
  CLI selector normalization.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import pytest

import tests
from tests import t


def _raise_on_zero(value: int) -> int:
    """Processor that divides 10 by ``value`` and raises on zero.

    Returns:
        The resulting ``int``.

    Raises:
        ValueError: If div zero.

    """
    if value == 0:
        msg = "div zero"
        raise ValueError(msg)
    return 10 // value


class TestsFlextCliUtilitiesCov:
    """Behavioral contract for CLI utility helpers."""

    @staticmethod
    def test_process_returns_mapped_values_on_success() -> None:
        """Verify that process returns mapped values on success."""
        result = tests.u.process([1, 2, 5], _raise_on_zero)
        tests.tm.ok(result)
        tests.tm.that(list(result.unwrap()), eq=[10, 5, 2])

    @staticmethod
    def test_process_fails_when_processor_raises() -> None:
        """Verify that process fails when processor raises."""
        result = tests.u.process([1, 0], _raise_on_zero)
        tests.tm.fail(result)
        tests.tm.that(result.error or "", has=tests.c.ParserBooleanToken.ZERO)

    @staticmethod
    def test_process_fails_loud_stops_at_first_failure() -> None:
        """Verify fails loud at the first failure with the original exception."""
        visited: list[int] = []

        def _tracking_raise_on_zero(value: int) -> int:
            visited.append(value)
            return _raise_on_zero(value)

        result = tests.u.process([1, 0, 5], _tracking_raise_on_zero)
        tests.tm.fail(result)
        tests.tm.that(visited, eq=[1, 0])
        tests.tm.that(result.exception, is_=ValueError)
        tests.tm.that(str(result.exception), eq="div zero")

    @staticmethod
    def test_process_predicate_excludes_items_before_processing() -> None:
        """Verify that process predicate excludes items before processing."""
        result = tests.u.process(
            [1, 0, 5], _raise_on_zero, predicate=lambda value: value != 0
        )
        tests.tm.ok(result)
        tests.tm.that(list(result.unwrap()), eq=[10, 2])

    @staticmethod
    @pytest.mark.parametrize("value", [None, "", "   "])
    def test_validate_not_empty_fails_for_empty_inputs(value: str | None) -> None:
        """Verify that validate not empty fails for empty inputs."""
        result = tests.u.Cli._validate_not_empty(value, name="project")
        tests.tm.fail(result)
        tests.tm.that(result.error or "", has="project")

    @staticmethod
    @pytest.mark.parametrize("value", ["name", " padded ", 0, 42])
    def test_validate_not_empty_succeeds_for_present_values(
        value: t.Cli.CliValue,
    ) -> None:
        """Verify that validate not empty succeeds for present values."""
        result = tests.u.Cli._validate_not_empty(value, name="project")
        tests.tm.ok(result)
        tests.tm.ok(result.unwrap())

    @staticmethod
    def test_project_names_flattens_repeated_and_comma_selectors() -> None:
        """Verify that project names flattens repeated and comma selectors."""
        result = tests.u.Cli._project_names_from_values("a,b", [" c ", "", "d,e"], None)
        tests.tm.that(result, eq=["a", "b", "c", "d", "e"])

    @staticmethod
    def test_project_names_returns_none_when_no_selectors() -> None:
        """Verify that project names returns none when no selectors."""
        tests.tm.that(tests.u.Cli._project_names_from_values(None), eq=None)
        tests.tm.that(tests.u.Cli._project_names_from_values("   "), eq=None)

    @staticmethod
    def test_project_numbers_flattens_and_converts_to_int() -> None:
        """Verify that project numbers flattens and converts to int."""
        result = tests.u.Cli._project_numbers_from_values(
            "1,2", [" 3 ", "", "4,5"], None
        )
        tests.tm.that(result, eq=[1, 2, 3, 4, 5])

    @staticmethod
    def test_project_numbers_uses_default_when_no_selectors() -> None:
        """Verify that project numbers uses default when no selectors."""
        result = tests.u.Cli._project_numbers_from_values(None, default=(7, 8))
        tests.tm.that(result, eq=[7, 8])

    @staticmethod
    def test_project_numbers_returns_none_without_selectors_or_default() -> None:
        """Verify that project numbers returns none without selectors or default."""
        tests.tm.that(tests.u.Cli._project_numbers_from_values(None), eq=None)
