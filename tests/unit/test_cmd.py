"""Behavioral tests for the public CLI runtime status surface (``cli.execute``).

Every assertion targets a return value (``r[T]`` outcome / public model state)
reachable through the public API — never logging format, private attributes, or
internal collaborators.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_cli
import tests


class TestsFlextCliCmd:
    """Public behavioral contract of the CLI runtime status facade."""

    @staticmethod
    def test_execute_reports_operational_runtime_payload() -> None:
        """execute() must succeed and expose the canonical status payload."""
        data = tests.tm.ok(flext_cli.cli.execute())

        tests.tm.that(data, is_=tests.p.Cli.RuntimeStatus)
        tests.tm.that(data.status, eq=tests.c.Cli.ServiceStatus.OPERATIONAL)
        tests.tm.that(data.service, eq=tests.c.Cli.FLEXT_CLI)
        tests.tm.that(data.version, eq=tests.c.Cli.CLI_VERSION)
        tests.tm.that(data.timestamp, is_=str)
        tests.tm.that(data.components, is_=tests.p.Cli.RuntimeComponents)

    @staticmethod
    def test_execute_is_deterministic_across_calls() -> None:
        """Repeated execute() calls must report identical stable identity fields."""
        first: tests.p.Cli.RuntimeStatus = tests.tm.ok(flext_cli.cli.execute())
        second: tests.p.Cli.RuntimeStatus = tests.tm.ok(flext_cli.cli.execute())

        tests.tm.that(first.status, eq=second.status)
        tests.tm.that(first.service, eq=second.service)
        tests.tm.that(first.version, eq=second.version)
