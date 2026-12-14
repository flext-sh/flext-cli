"""Behavioral tests for public CLI option annotation resolution.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path
from typing import cast

import tests
from tests import t


class TestsFlextCliOptions:
    """Observable contracts for Typer-compatible public annotations."""

    @staticmethod
    def test_tuple_field_becomes_repeated_typer_input() -> None:
        """Canonical tuple fields accept repeated CLI values through a list."""
        resolved = tests.u.Cli.resolve_typer_annotation(
            cast("t.Cli.RuntimeAnnotation", tuple[Path, ...]),
        )

        tests.tm.that(resolved, eq=list[Path])
