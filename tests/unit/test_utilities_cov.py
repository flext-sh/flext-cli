"""Verify processing, predicate filtering and failure propagation.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import tests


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
    def test_project_numbers_preserve_selector_order_and_defaults() -> None:
        """Repeated and comma-separated selectors take precedence over defaults."""
        select = tests.u.Cli.project_numbers_from_values
        tests.tm.that(select("1,2", [" 3 ", "4,5"], default=(9,)), eq=[1, 2, 3, 4, 5])
        tests.tm.that(select(None, default=(7, 8)), eq=[7, 8])
        tests.tm.that(select(None), eq=None)
