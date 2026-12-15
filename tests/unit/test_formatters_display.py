"""Behavioral tests for the FlextCliFormatters display contract.

These tests assert the OBSERVABLE terminal output produced by the public
``FlextCliFormatters`` display API (exposed via the ``cli`` facade). The
captured stdout is the real user-facing contract: the emoji/symbol, the
formatted line layout and the zero-padded progress counter. No private
attributes, collaborators or Rich internals are inspected -- only what a user
of the CLI actually sees.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import pytest

import flext_cli
import tests
from tests import c, t


class TestsFlextCliFormattersDisplay:
    """Observable-behavior tests for the formatter display contract."""

    # ── display_text ──────────────────────────────────────────────────

    @staticmethod
    @pytest.mark.parametrize("style", ["bold red", "dim", None])
    def test_display_text_emits_text_regardless_of_style(
        capsys: t.Tests.CaptureFixture[str],
        style: str | None,
    ) -> None:
        """Verify that display text emits text regardless of style."""
        if style is not None:
            flext_cli.cli.display_text("visible words", style=style)
        else:
            flext_cli.cli.display_text("visible words")

        tests.tm.that(capsys.readouterr().out, has="visible words")

    @staticmethod
    def test_display_text_is_repeatable(capsys: t.Tests.CaptureFixture[str]) -> None:
        """Verify that display text is repeatable."""
        flext_cli.cli.display_text("echo")
        flext_cli.cli.display_text("echo")

        tests.tm.that(capsys.readouterr().out.count("echo"), eq=2)

    # ── display_message ───────────────────────────────────────────────

    @staticmethod
    @pytest.mark.parametrize(
        ("message_type", "expected_marker"),
        [
            (c.Cli.MessageTypes.INFO, "i"),
            (c.Cli.MessageTypes.SUCCESS, "✅"),
            (c.Cli.MessageTypes.ERROR, "❌"),
            (c.Cli.MessageTypes.WARNING, "⚠"),
            (c.Cli.MessageTypes.DEBUG, "D"),
            (None, "i"),  # None resolves to the default INFO marker
        ],
    )
    def test_display_message_prefixes_type_marker_and_keeps_text(
        capsys: t.Tests.CaptureFixture[str],
        message_type: c.Cli.MessageTypes | None,
        expected_marker: str,
    ) -> None:
        """Verify that display message prefixes type marker and keeps text."""
        flext_cli.cli.display_message("payload text", message_type)

        captured = capsys.readouterr()
        out = captured.err if message_type == c.Cli.MessageTypes.ERROR else captured.out
        tests.tm.that(out, has="payload text")
        tests.tm.that(out, has=expected_marker)
        tests.tm.that(
            captured.out if message_type == c.Cli.MessageTypes.ERROR else captured.err,
            eq="",
        )

    # ── display_progress ──────────────────────────────────────────────

    @staticmethod
    @pytest.mark.parametrize(
        ("current", "total", "expected_counter"),
        [(3, 10, "[03/10]"), (5, 5, "[5/5]"), (1, 100, "[001/100]"), (0, 8, "[0/8]")],
    )
    def test_display_progress_zero_pads_counter_to_total_width(
        capsys: t.Tests.CaptureFixture[str],
        current: int,
        total: int,
        expected_counter: str,
    ) -> None:
        """Verify that display progress zero pads counter to total width."""
        flext_cli.cli.display_progress(current, total, "Processing")

        out = capsys.readouterr().out
        tests.tm.that(out, has=expected_counter)
        tests.tm.that(out, has="Processing")

    @staticmethod
    def test_display_progress_appends_detail_when_present(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Verify that display progress appends detail when present."""
        flext_cli.cli.display_progress(3, 10, "Steps", detail="loading")

        tests.tm.that(capsys.readouterr().out, has="loading")

    @staticmethod
    def test_display_progress_omits_detail_when_empty(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Verify that display progress omits detail when empty."""
        flext_cli.cli.display_progress(3, 10, "Steps")

        out = capsys.readouterr().out.strip()
        tests.tm.ok(out.endswith("Steps"))
