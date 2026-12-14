"""Observable contracts of the process, tree, markdown, and DOCX owner split.

Each case drives the public ``u.Cli`` facade with real children, real
directories, and real rendered bytes, so the assertions hold whichever
internal owner carries the behavior.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from io import BytesIO
from pathlib import Path

import flext_infra
from docx import Document
from docx.enum.section import WD_ORIENT

import tests
from tests import c


class TestsFlextCliUtilitiesSplitOwners:
    """Public behavior preserved across the decomposed utility owners."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_unchecked_feeds_stdin_and_keeps_streams_and_exit_apart() -> None:
        """A non-zero child keeps its exit code, stdout, and stderr distinct."""
        result = tests.u.Cli.run(
            [
                sys.executable,
                "-c",
                (
                    "import sys; sys.stdout.write(sys.stdin.read().upper()); "
                    "sys.stderr.write('warn'); sys.exit(3)"
                ),
            ],
            tests.m.Cli.RunRequest(input_data="payload", check=False),
        )
        output = tests.tm.ok(result)
        tests.tm.that(output.stdout, eq="PAYLOAD")
        tests.tm.that(output.stderr, eq="warn")
        tests.tm.that(output.outcome.raw_return_code, eq=3)
        tests.tm.that(output.outcome.timed_out, eq=False)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_run_fails_with_the_typed_exit_outcome() -> None:
        """The checked runner carries the child exit in its error data."""
        result = tests.u.Cli.run([sys.executable, "-c", "raise SystemExit(4)"])
        tests.tm.fail(result)
        error_data = tests.tm.not_none(result.error_data)
        tests.tm.that(error_data[c.Cli.PROCESS_EXIT_CODE_KEY], eq=4)
        tests.tm.that(error_data[c.Cli.PROCESS_TIMED_OUT_KEY], eq=False)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_timeout_terminates_the_child_and_reports_it() -> None:
        """A child past its deadline is reaped and reported as timed out."""
        sleeper = [sys.executable, "-c", "import time; time.sleep(30)"]
        raw = tests.tm.ok(
            tests.u.Cli.run(sleeper, tests.m.Cli.RunRequest(timeout=1, check=False))
        )
        tests.tm.that(raw.outcome.timed_out, eq=True)
        tests.tm.that(raw.outcome.raw_return_code, ne=0)
        checked = tests.u.Cli.run(sleeper, tests.m.Cli.RunRequest(timeout=1))
        tests.tm.fail(checked)
        tests.tm.that(
            tests.tm.not_none(checked.error_data)[c.Cli.PROCESS_TIMED_OUT_KEY],
            eq=True,
        )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_bytes_output_preserves_undecodable_output() -> None:
        """Byte-exact capture keeps bytes that are not valid UTF-8."""
        result = tests.u.Cli.run(
            [
                sys.executable,
                "-c",
                "import sys; sys.stdout.buffer.write(bytes([0, 255]))",
            ],
            tests.m.Cli.RunRequest(check=False, output=c.Cli.ProcessOutputMode.BYTES),
        )
        tests.tm.that(tests.tm.ok(result).stdout_bytes, eq=bytes([0, 255]))

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_file_output_combines_or_separates_stderr(tmp_path: Path) -> None:
        """Without a stderr sink both streams share the output file."""
        script = [
            sys.executable,
            "-c",
            "import sys; print('out', flush=True); print('err', file=sys.stderr)",
        ]
        combined = tmp_path / "combined.txt"
        combined_outcome = tests.tm.ok(
            tests.u.Cli.run(
                script,
                tests.m.Cli.RunRequest(
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=combined,
                ),
            ).map(lambda output: output.outcome),
        )
        tests.tm.that(combined_outcome.raw_return_code, eq=0)
        tests.tm.that(combined.read_text(encoding=c.DEFAULT_ENCODING), has="out")
        tests.tm.that(combined.read_text(encoding=c.DEFAULT_ENCODING), has="err")

        stdout_file = tmp_path / "stdout.txt"
        stderr_file = tmp_path / "stderr.txt"
        _ = tests.tm.ok(
            tests.u.Cli.run(
                script,
                tests.m.Cli.RunRequest(
                    stderr_file=stderr_file,
                    check=False,
                    output=c.Cli.ProcessOutputMode.FILE,
                    output_file=stdout_file,
                ),
            ).map(lambda output: output.outcome),
        )
        tests.tm.that(stdout_file.read_text(encoding=c.DEFAULT_ENCODING), eq="out\n")
        tests.tm.that(stderr_file.read_text(encoding=c.DEFAULT_ENCODING), eq="err\n")

    @staticmethod
    def test_directory_inventory_backs_query_verification(tmp_path: Path) -> None:
        """Queries hold against the inventory and fail once the tree changes."""
        root = tmp_path / "root"
        root.mkdir()
        (root / "leaf").write_text("data", encoding=c.DEFAULT_ENCODING)
        (root / "nested").mkdir()
        inventory = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_directory(root))
        tests.tm.that(
            tuple((entry.name, entry.kind) for entry in inventory.entries),
            eq=(("leaf", "file"), ("nested", "directory")),
        )
        queried = tests.m.Cli.AtomicDirectoryInventory.model_validate({
            "root": inventory.root,
            "entries": inventory.entries,
            "queries": (("absent", "exists"), ("leaf", "isfile"), ("nested", "isdir")),
        })
        tests.tm.that(
            tests.tm.ok(tests.u.Cli.atomic_verify_directory_queries((queried,), ())),
            eq=True,
        )
        (root / "absent").mkdir()
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="source directory query changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries((queried,), ())

    @staticmethod
    def test_markdown_link_owner_rewrites_and_unlinks_one_line() -> None:
        """Link discovery, target rewrite, and unlink agree on one line."""
        text = "See [guide](a.md) and ![logo](b.png).\n"
        links = tests.u.Cli.markdown_links(text)
        tests.tm.that(
            tuple((link.target, link.image) for link in links),
            eq=(("a.md", False), ("b.png", True)),
        )
        rewritten, count = tests.u.Cli.markdown_rewrite_link_targets(
            text,
            lambda link: "c.md" if link.target == "a.md" else None,
        )
        tests.tm.that(count, eq=1)
        tests.tm.that(rewritten, eq="See [guide](c.md) and ![logo](b.png).\n")
        tests.tm.that(
            tests.u.Cli.markdown_unlink(rewritten, lambda link: not link.image),
            eq="See guide and ![logo](b.png).\n",
        )

    @staticmethod
    def test_docx_render_applies_font_table_and_section_layout() -> None:
        """Formatting and layout owners both reach the rendered document."""
        cell = tests.m.Cli.DocxTableCellPlan(
            paragraphs=(
                tests.m.Cli.DocxParagraphPlan(
                    runs=(tests.m.Cli.DocxRunPlan(text="A1"),)
                ),
            ),
        )
        plan = tests.m.Cli.DocxDocumentPlan(
            paragraphs=(
                tests.m.Cli.DocxParagraphPlan(
                    runs=(
                        tests.m.Cli.DocxRunPlan(
                            text="Heading",
                            style=tests.m.Cli.DocxRunStyleSpec(
                                font=tests.m.Cli.DocxFontSpec(bold=True, size=14),
                            ),
                        ),
                    ),
                ),
            ),
            tables=(
                tests.m.Cli.DocxTablePlan(
                    rows=(
                        tests.m.Cli.DocxTableRowPlan(
                            cells=(cell, tests.m.Cli.DocxTableCellPlan()),
                        ),
                    ),
                ),
            ),
            sections=(
                tests.m.Cli.DocxSectionPlan(
                    orientation="landscape",
                    width=10058400,
                    height=7772400,
                    left_margin=457200,
                ),
            ),
        )
        rendered = tests.tm.ok(
            tests.u.Cli.docx_render(
                tests.m.Cli.DocxRenderRequest(plan=plan, source_date_epoch=0)
            ),
        )
        document = Document(BytesIO(rendered.content))
        run = document.paragraphs[0].runs[0]
        tests.tm.that(run.text, eq="Heading")
        tests.tm.that(run.font.bold, eq=True)
        tests.tm.that(tests.tm.not_none(run.font.size).pt, eq=14.0)
        table = document.tables[0]
        tests.tm.that(len(table.columns), eq=2)
        tests.tm.that(table.cell(0, 0).text, eq="A1")
        section = document.sections[-1]
        tests.tm.that(section.orientation, eq=WD_ORIENT.LANDSCAPE)
        tests.tm.that(section.page_width, eq=10058400)
        tests.tm.that(section.left_margin, eq=457200)

    @staticmethod
    def test_supplied_options_reject_a_structural_look_alike_context() -> None:
        """Only the context Typer injects passes, not a look-alike value."""

        class LookAlikeContext(tuple[str, ...]):
            """Option value that also exposes ``get_parameter_source``."""

            __slots__ = ()

            @staticmethod
            def get_parameter_source(name: str) -> None:
                """Answer like a context without being one."""
                del name

        options: dict[str, tests.t.Cli.CliValue] = {
            "ctx": LookAlikeContext(("ctx",)),
            "flag": True,
        }
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            TypeError, match="Typer did not inject"
        ):
            tests.u.Cli.framework_supplied_options(options, "ctx")
