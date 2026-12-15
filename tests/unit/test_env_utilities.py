"""Behavioral tests for the ``u.Cli.env_read`` environment-mapping primitive.

Exercises the observable public contract of ``FlextCliUtilitiesEnv.env_read``
exposed through the canonical ``u.Cli`` namespace: reading a single value from
an injected mapping and the unset-is-empty contract.

Modules tested: flext_cli._utilities.env.FlextCliUtilitiesEnv

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

import tests


class TestsFlextCliUtilitiesEnv:
    """Read a single environment variable by name through ``u.Cli``."""

    @staticmethod
    def test_env_read_returns_value_when_set() -> None:
        """A set environment variable is returned by name."""
        result = tests.u.Cli.env_read(
            tests.c.Tests.ENV_READ_PROBE_NAME,
            {tests.c.Tests.ENV_READ_PROBE_NAME: tests.c.Tests.ENV_READ_PROBE_VALUE},
        )

        tests.tm.that(tests.tm.ok(result), eq=tests.c.Tests.ENV_READ_PROBE_VALUE)

    @staticmethod
    def test_env_read_returns_empty_when_unset() -> None:
        """An unset environment variable resolves to an empty string, not a failure."""
        result = tests.u.Cli.env_read(tests.c.Tests.ENV_READ_ABSENT_NAME, {})

        tests.tm.that(tests.tm.ok(result), eq="")

    @staticmethod
    def test_env_read_name_is_data() -> None:
        """The variable name is a plain argument, so callers pass it as data."""
        for name, expected in tests.c.Tests.ENV_READ_CASES.items():
            tests.tm.that(
                tests.tm.ok(tests.u.Cli.env_read(name, tests.c.Tests.ENV_READ_CASES)),
                eq=expected,
            )
