"""Behavioral tests for ``u.Cli`` output helpers (public contract).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

import tests
from tests import c, t

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliOutputPayloads:
    """Contract of the pure builders and stdout emitters exposed via ``u.Cli``."""

    # ---- pure resolvers -------------------------------------------------

    @staticmethod
    def test_resolve_message_type_none_falls_back_to_default() -> None:
        """Verify that resolve message type none falls back to default."""
        tests.tm.that(
            tests.u.Cli._output_resolve_message_type(None)
            == c.Cli.OUTPUT_DEFAULT_MESSAGE_TYPE,
            eq=True,
        )

    @staticmethod
    @pytest.mark.parametrize(
        "msg_type",
        [
            c.Cli.MessageTypes.SUCCESS,
            c.Cli.MessageTypes.ERROR,
            c.Cli.MessageTypes.WARNING,
            c.Cli.MessageTypes.INFO,
        ],
    )
    def test_resolve_message_type_preserves_explicit_value(
        msg_type: c.Cli.MessageTypes,
    ) -> None:
        """Verify that resolve message type preserves explicit value."""
        tests.tm.that(tests.u.Cli._output_resolve_message_type(msg_type), eq=msg_type)

    # ---- message payload ------------------------------------------------

    @staticmethod
    @pytest.mark.parametrize(
        "msg_type",
        [
            c.Cli.MessageTypes.SUCCESS,
            c.Cli.MessageTypes.ERROR,
            c.Cli.MessageTypes.WARNING,
            c.Cli.MessageTypes.INFO,
            None,
        ],
    )
    def test_message_payload_carries_message_and_canonical_style(
        msg_type: c.Cli.MessageTypes | None,
    ) -> None:
        """Verify that message payload carries message and canonical style."""
        text, style = tests.u.Cli.output_message_payload("hello", msg_type)
        resolved = tests.u.Cli._output_resolve_message_type(msg_type)
        expected_style = c.Cli.MESSAGE_STYLE_MAP[resolved]
        expected_emoji = c.Cli.MESSAGE_EMOJI_MAP[resolved]
        tests.tm.that(text, eq=f"{expected_emoji} hello")
        tests.tm.that(style, eq=expected_style)

    # ---- progress line --------------------------------------------------

    @staticmethod
    def test_progress_line_zero_pads_and_appends_detail() -> None:
        """Verify that progress line zero pads and appends detail."""
        line = tests.u.Cli.output_progress_line(3, 10, "project-x", detail="building")
        tests.tm.that(line, eq="[03/10] project-x building")

    @staticmethod
    def test_progress_line_omits_detail_when_empty() -> None:
        """Verify that progress line omits detail when empty."""
        line = tests.u.Cli.output_progress_line(1, 5, "label", detail="")
        tests.tm.that(line, eq="[1/5] label")

    # ---- status line ----------------------------------------------------

    @staticmethod
    def test_status_line_success_includes_timing_and_green_style() -> None:
        """Verify that status line success includes timing and green style."""
        line, style = tests.u.Cli.output_status_line(
            "build",
            "flext-cli",
            success=True,
            elapsed=1.23,
        )
        tests.tm.that(line, has="(1.23s)")
        tests.tm.that(line, has=c.Cli.SYMBOL_SUCCESS_MARK)
        tests.tm.that(style, eq=c.Cli.MessageStyles.BOLD_GREEN)

    @staticmethod
    def test_status_line_failure_without_elapsed_omits_timing() -> None:
        """Verify that status line failure without elapsed omits timing."""
        line, style = tests.u.Cli.output_status_line(
            "test",
            "flext-core",
            success=False,
            elapsed=None,
        )
        tests.tm.that(line, lacks="s)")
        tests.tm.that(line, has=c.Cli.SYMBOL_FAILURE_MARK)
        tests.tm.that(style, eq=c.Cli.MessageStyles.BOLD_RED)

    # ---- gate line ------------------------------------------------------

    @staticmethod
    def test_gate_line_passed_shows_name_message_and_green_style() -> None:
        """Verify that gate line passed shows name message and green style."""
        line, style = tests.u.Cli.output_gate_line("ruff", passed=True, message="clean")
        tests.tm.that(line, has="ruff")
        tests.tm.that(line, has="clean")
        tests.tm.that(style, eq=c.Cli.MessageStyles.BOLD_GREEN)

    @staticmethod
    def test_gate_line_failed_without_message_shows_name_and_red_style() -> None:
        """Verify that gate line failed without message shows name and red style."""
        line, style = tests.u.Cli.output_gate_line("mypy", passed=False, message="")
        tests.tm.that(line, has="mypy")
        tests.tm.that(style, eq=c.Cli.MessageStyles.BOLD_RED)

    # ---- summary / debug / table error ---------------------------------

    @staticmethod
    def test_summary_content_reports_all_counts() -> None:
        """Verify that summary content reports all counts."""
        content = tests.u.Cli.output_summary_content(
            total=10, success=8, failed=1, skipped=0
        )
        tests.tm.that(content, eq="Total: 10  Success: 8  Failed: 1  Skipped: 0")

    @staticmethod
    def test_debug_line_labels_message_and_uses_dim_style() -> None:
        """Verify that debug line labels message and uses dim style."""
        line, style = tests.u.Cli.output_debug_line("hello debug")
        tests.tm.that(line, has="hello debug")
        tests.tm.that(line, has=c.Cli.OUTPUT_LOG_LEVEL_DEBUG)
        tests.tm.that(style, eq=c.Cli.MessageStyles.DIM)

    @staticmethod
    def test_table_error_uses_given_message_with_red_style() -> None:
        """Verify that table error uses given message with red style."""
        line, style = tests.u.Cli.output_table_error("col mismatch")
        tests.tm.that(line, has="col mismatch")
        tests.tm.that(style, eq=c.Cli.MessageStyles.BOLD_RED)

    @staticmethod
    def test_table_error_falls_back_to_unknown_error() -> None:
        """Verify that table error falls back to unknown error."""
        line, _style = tests.u.Cli.output_table_error(None)
        tests.tm.that(line, has=c.Cli.ERR_UNKNOWN_ERROR)


class TestsFlextCliOutputEmission:
    """Observable output emission and report destinations."""

    @staticmethod
    def test_emit_raw_writes_text_verbatim(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Verify that emit raw writes text verbatim."""
        tests.u.Cli.emit_raw("hello test\n")
        tests.tm.that(capsys.readouterr().out, eq="hello test\n")

    @staticmethod
    def test_info_emits_message_with_info_level(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Verify that info emits message with info level."""
        tests.u.Cli.info("test info")
        out = capsys.readouterr().out
        tests.tm.that(out, has="test info")
        tests.tm.that(out, has=c.Cli.OUTPUT_LOG_LEVEL_INFO)

    @staticmethod
    def test_error_with_detail_emits_both_lines(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Verify that error with detail emits both lines."""
        tests.u.Cli.error("fail msg", detail="extra detail")
        captured = capsys.readouterr()
        out = captured.err
        tests.tm.that(out, has="fail msg")
        tests.tm.that(out, has="extra detail")
        tests.tm.that(captured.out, eq="")

    @staticmethod
    def test_error_without_detail_omits_detail_indent(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Verify that error without detail omits detail indent."""
        tests.u.Cli.error("just error")
        captured = capsys.readouterr()
        out = captured.err
        tests.tm.that(out, has="just error")
        tests.tm.fail(out.endswith("  \n"))
        tests.tm.that(captured.out, eq="")

    @staticmethod
    def test_warning_emits_message_with_warning_level(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Verify that warning emits message with warning level."""
        tests.u.Cli.warning("be warned")
        out = capsys.readouterr().out
        tests.tm.that(out, has="be warned")
        tests.tm.that(out, has=c.Cli.OUTPUT_LOG_LEVEL_WARNING)

    @staticmethod
    def test_debug_emits_message_with_debug_level(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Verify that debug emits message with debug level."""
        tests.u.Cli.debug("debug message")
        out = capsys.readouterr().out
        tests.tm.that(out, has="debug message")
        tests.tm.that(out, has=c.Cli.OUTPUT_LOG_LEVEL_DEBUG)

    @staticmethod
    def test_header_frames_title_with_rules(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Verify that header frames title with rules."""
        tests.u.Cli.header("My Title")
        out = capsys.readouterr().out
        tests.tm.that(out, has="My Title")
        tests.tm.that(out, has="=" * c.Cli.OUTPUT_HEADER_RULE_WIDTH)

    @staticmethod
    def test_progress_emits_project_and_verb(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Verify that progress emits project and verb."""
        tests.u.Cli.progress(2, 5, "my-proj", "build")
        out = capsys.readouterr().out
        tests.tm.that(out, has="my-proj")
        tests.tm.that(out, has="build")

    @staticmethod
    @pytest.mark.parametrize(
        ("result", "symbol"),
        [(True, c.Cli.OUTPUT_STATUS_OK), (False, c.Cli.OUTPUT_STATUS_FAIL)],
    )
    def test_status_emits_project_and_result_symbol(
        capsys: t.Tests.CaptureFixture[str],
        *,
        result: bool,
        symbol: str,
    ) -> None:
        """Verify that status emits project and result symbol."""
        tests.u.Cli.status("build", "flext-cli", result=result, elapsed=0.5)
        out = capsys.readouterr().out
        tests.tm.that(out, has="flext-cli")
        tests.tm.that(out, has=symbol)

    @staticmethod
    def test_gate_result_emits_gate_name(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Verify that gate result emits gate name."""
        tests.u.Cli.gate_result("ruff", 0, passed=True, elapsed=0.2)
        out = capsys.readouterr().out
        tests.tm.that(out, has="ruff")
        tests.tm.that(out, has=c.Cli.OUTPUT_STATUS_OK)

    @staticmethod
    def test_summary_emits_verb_and_counts(
        capsys: t.Tests.CaptureFixture[str],
    ) -> None:
        """Verify that summary emits verb and counts."""
        tests.u.Cli.summary(
            tests.m.Tests.SummaryStats(
                verb="check",
                total=5,
                success=4,
                failed=1,
                skipped=0,
                elapsed=2.5,
            ),
        )
        out = capsys.readouterr().out
        tests.tm.that(out, has="check")
        tests.tm.that(out, has="Total: 5")

    # ---- report path resolution ----------------------------------------

    @staticmethod
    def test_resolve_report_dir_workspace_scope_includes_scope_and_verb(
        tmp_path: Path,
    ) -> None:
        """Verify that resolve report dir workspace scope includes scope and verb."""
        result = tests.u.Cli.resolve_report_dir(
            tmp_path,
            c.Cli.OUTPUT_SCOPE_WORKSPACE,
            "check",
        )
        tests.tm.that(result.parent.name, eq=c.Cli.OUTPUT_SCOPE_WORKSPACE)
        tests.tm.that(result.name, eq="check")

    @staticmethod
    def test_resolve_report_dir_project_scope_ends_with_verb(
        tmp_path: Path,
    ) -> None:
        """Verify that resolve report dir project scope ends with verb."""
        result = tests.u.Cli.resolve_report_dir(tmp_path, "project", "test")
        tests.tm.that(result.name, eq="test")
        tests.tm.that(result.parent.name, eq=c.Cli.OUTPUT_REPORTS_DIR_NAME)

    @staticmethod
    def test_resolve_report_path_appends_filename(tmp_path: Path) -> None:
        """Verify that resolve report path appends filename."""
        result = tests.u.Cli.resolve_report_path(
            str(tmp_path),
            c.Cli.OUTPUT_SCOPE_WORKSPACE,
            "check",
            "report.json",
        )
        tests.tm.that(result.name, eq="report.json")
        tests.tm.that(
            result.parent,
            eq=tests.u.Cli.resolve_report_dir(
                tmp_path,
                c.Cli.OUTPUT_SCOPE_WORKSPACE,
                "check",
            ),
        )
