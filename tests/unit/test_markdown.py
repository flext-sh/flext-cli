"""Behavioral tests for the public Markdown utility contract (``u.Cli.markdown_*``).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import tests


class TestsFlextCliMarkdown:
    """Assert the observable contract of the ``u.Cli`` Markdown helpers."""

    _DOCUMENT = (
        "# Title\n"
        "\n"
        "Run `make check` and see [guide](docs/guide.md).\n"
        "Wrapped ![chart](img/c.png) and `[fake](x.md)` code.\n"
        "\n"
        "- item\n"
        "\n"
        "  ```python notest\n"
        "  value = 1\n"
        "  ```\n"
        "\n"
        "~~~bash\n"
        "echo [no](link.md)\n"
        "~~~\n"
        "\n"
        "[ref][r] and <https://example.com>\n"
        "\n"
        "[r]: docs/ref.md\n"
    )

    @staticmethod
    def test_fences_carry_language_body_lines_and_nesting() -> None:
        """Backtick and tilde fences are located with verbatim bodies."""
        fences = tests.u.Cli.markdown_fences(TestsFlextCliMarkdown._DOCUMENT)
        tests.tm.that(
            [
                (f.language, f.info, f.code, f.opening_line, f.closing_line, f.nested)
                for f in fences
            ],
            eq=[
                ("python", "python notest", "value = 1\n", 8, 10, True),
                ("bash", "bash", "echo [no](link.md)\n", 12, 14, False),
            ],
        )

    @staticmethod
    def test_links_exclude_code_and_autolinks_and_keep_lines() -> None:
        """Links inside code never surface; reference and image links do."""
        links = tests.u.Cli.markdown_links(TestsFlextCliMarkdown._DOCUMENT)
        tests.tm.that(
            [(link.target, link.line, link.image) for link in links],
            eq=[
                ("docs/guide.md", 3, False),
                ("img/c.png", 4, True),
                ("docs/ref.md", 16, False),
            ],
        )

    @staticmethod
    def test_multiline_code_keeps_literal_links_and_locates_the_real_link() -> None:
        """Rewriting a link after code must leave the same target inside it intact."""
        target = "../architecture/adr/guide.md#decision-7"
        literal = f"`example\n[inside]({target})`\n"
        source = f"{literal}[outside]({target})\n"

        links = tests.u.Cli.markdown_links(source)
        tests.tm.that(
            [(link.target, link.line, link.image) for link in links],
            eq=[(target, 3, False)],
        )
        tests.tm.that(
            tests.u.Cli.markdown_unlink(source, lambda link: link.target == target),
            eq=f"{literal}outside\n",
        )
        tests.tm.that(
            tests.u.Cli.markdown_rewrite_link_targets(source, lambda _link: "new.md"),
            eq=(f"{literal}[outside](new.md)\n", 1),
        )

    @staticmethod
    def test_code_span_prefix_restarts_on_the_closing_line() -> None:
        """A following span sees the rendered tail on its own physical line."""
        spans = tests.u.Cli.markdown_code_spans("pre `` a\nb\nc `` then `d`\n")
        tests.tm.that(
            [(span.content, span.prefix, span.line) for span in spans],
            eq=[("a b c", "pre ", 1), ("d", "c then ", 3)],
        )

    @staticmethod
    def test_link_destinations_are_verbatim() -> None:
        """Destinations keep spaces and characters exactly as authored."""
        links = tests.u.Cli.markdown_links("[a](<my file.md>) [b](%7Ex.md)\n")
        tests.tm.that([link.target for link in links], eq=["my file.md", "%7Ex.md"])

    @staticmethod
    def test_code_spans_report_preceding_prose() -> None:
        """Each span carries the rendered prose before it on its line."""
        spans = tests.u.Cli.markdown_code_spans("**Run** `make check` then ``a ` b``\n")
        tests.tm.that(
            [(span.content, span.prefix, span.line) for span in spans],
            eq=[("make check", "Run ", 1), ("a ` b", "Run make check then ", 1)],
        )

    @staticmethod
    def test_headings_cover_atx_and_setext() -> None:
        """ATX and setext headings are inventoried with level and line."""
        headings = tests.u.Cli.markdown_headings("Top\n===\n\n## Next `x`\n")
        tests.tm.that(
            [(heading.level, heading.text, heading.line) for heading in headings],
            eq=[(1, "Top", 1), (2, "Next `x`", 4)],
        )

    @staticmethod
    def test_rewrite_fences_keeps_container_prefix_and_prose() -> None:
        """A rewritten nested body keeps its list indentation; prose is unchanged."""
        document = TestsFlextCliMarkdown._DOCUMENT
        nested = tests.u.Cli.markdown_fences(document)[0]
        rewritten = tests.u.Cli.markdown_rewrite_fences(
            document,
            dict.fromkeys([nested], (nested.info, "value = 2\n\nother = 3")),
        )
        tests.tm.that(
            rewritten,
            eq=document.replace("  value = 1\n", "  value = 2\n\n  other = 3\n"),
        )

    @staticmethod
    def test_rewrite_fences_inside_block_quote() -> None:
        """Quote markers are re-applied to every rewritten body line."""
        document = "> ```py\n> a\n> ```\n"
        (fence,) = tests.u.Cli.markdown_fences(document)
        rewritten = tests.u.Cli.markdown_rewrite_fences(
            document,
            dict.fromkeys([fence], ("python", "b\n")),
        )
        tests.tm.that(rewritten, eq="> ```python\n> b\n> ```\n")

    @staticmethod
    def test_rewrite_fences_closes_unterminated_fence() -> None:
        """An unterminated fence is closed after its rewritten body."""
        document = "text\n\n```python\nx=1\n"
        (fence,) = tests.u.Cli.markdown_fences(document)
        rewritten = tests.u.Cli.markdown_rewrite_fences(
            document,
            dict.fromkeys([fence], (fence.info, "x = 1\n")),
        )
        tests.tm.that(rewritten, eq="text\n\n```python\nx = 1\n```\n")

    @staticmethod
    def test_rewrite_link_targets_counts_and_preserves_labels() -> None:
        """Only selected inline destinations change; code spans stay intact."""
        rewritten, count = tests.u.Cli.markdown_rewrite_link_targets(
            "[a `x`](one) and [b](<two>) and `[c](one)`\n",
            lambda link: f"{link.target}.md" if link.target != "two" else None,
        )
        tests.tm.that(
            (rewritten, count),
            eq=("[a `x`](one.md) and [b](<two>) and `[c](one)`\n", 1),
        )

    @staticmethod
    def test_rewrite_link_targets_reaches_reference_definitions() -> None:
        """A reference definition carries its uses' destination and is rewritten."""
        source = "See [law][law] and [law] again.\n\n[law]: https://one.example/x\n"
        rewritten, count = tests.u.Cli.markdown_rewrite_link_targets(
            source,
            lambda link: (
                "https://two.example/y"
                if link.target == "https://one.example/x"
                else None
            ),
        )
        tests.tm.that(
            (rewritten, count),
            eq=(
                "See [law][law] and [law] again.\n\n[law]: https://two.example/y\n",
                1,
            ),
        )

    @staticmethod
    def test_rewrite_link_targets_leaves_definitions_inside_code() -> None:
        """A definition-shaped line inside a fence is data, never rewritten."""
        source = (
            "```text\n[law]: https://one.example/x\n```\n\n"
            "[law]: https://one.example/x\n"
        )
        rewritten, count = tests.u.Cli.markdown_rewrite_link_targets(
            source,
            lambda _link: "https://two.example/y",
        )
        tests.tm.that(
            (rewritten, count),
            eq=(
                (
                    "```text\n[law]: https://one.example/x\n```\n\n"
                    "[law]: https://two.example/y\n"
                ),
                1,
            ),
        )

    @staticmethod
    def test_unlink_keeps_label_and_images() -> None:
        """Selected links collapse to their label; images are untouched."""
        rewritten = tests.u.Cli.markdown_unlink(
            "See [the `guide`](a.md), [web](https://x.io) ![i](a.png)\n",
            lambda link: not link.image and not link.target.startswith("https:"),
        )
        tests.tm.that(
            rewritten, eq="See the `guide`, [web](https://x.io) ![i](a.png)\n"
        )

    @staticmethod
    def test_unlink_realigns_the_table_it_shortens() -> None:
        """A table aligned before unlinking stays aligned; other tables are kept."""
        rewritten = tests.u.Cli.markdown_unlink(
            "| Guide             | Rule |\n"
            "| ----------------- | ---- |\n"
            "| [setup](setup.md) | D8   |\n"
            "\n"
            "| kept |\n"
            "| --- |\n",
            lambda link: not link.image,
        )
        tests.tm.that(
            rewritten,
            eq=(
                "| Guide | Rule |\n"
                "| ----- | ---- |\n"
                "| setup | D8   |\n"
                "\n"
                "| kept |\n"
                "| --- |\n"
            ),
        )

    @staticmethod
    def test_align_tables_pads_every_table_and_keeps_prose() -> None:
        """Every table is aligned to its widest cell; text around it is kept."""
        aligned = tests.u.Cli.markdown_align_tables(
            "Intro.\n"
            "\n"
            "| Verb | Inputs |\n"
            "| --- | ---: |\n"
            "| `setup` | FLEXT, RECREATE |\n"
            "| `gen` | — |\n"
        )
        tests.tm.that(
            aligned,
            eq=(
                "Intro.\n"
                "\n"
                "| Verb    |          Inputs |\n"
                "| ------- | --------------: |\n"
                "| `setup` | FLEXT, RECREATE |\n"
                "| `gen`   |               — |\n"
            ),
        )

    @staticmethod
    def test_wrap_reflows_prose_and_keeps_structure_and_fences() -> None:
        """Long prose wraps with hanging indents; headings, tables and fences stay."""
        long_line = "alpha beta gamma delta epsilon zeta eta theta iota kappa"
        document = (
            f"# {long_line}\n"
            f"{long_line}\n"
            f"- {long_line}\n"
            f"> {long_line}\n"
            f"1. {long_line}\n"
            f"| {long_line} |\n"
            f"```text\n{long_line}\n```\n"
        )
        width = 24

        wrapped = tests.u.Cli.markdown_wrap(document, width)

        tests.tm.that(
            wrapped,
            eq=(
                f"# {long_line}\n"
                "alpha beta gamma delta\n"
                "epsilon zeta eta theta\n"
                "iota kappa\n"
                "- alpha beta gamma delta\n"
                "  epsilon zeta eta theta\n"
                "  iota kappa\n"
                "> alpha beta gamma delta\n"
                "> epsilon zeta eta theta\n"
                "> iota kappa\n"
                "1. alpha beta gamma\n"
                "   delta epsilon zeta\n"
                "   eta theta iota kappa\n"
                f"| {long_line} |\n"
                f"```text\n{long_line}\n```\n"
            ),
        )
        tests.tm.that(tests.u.Cli.markdown_wrap(wrapped, width), eq=wrapped)
