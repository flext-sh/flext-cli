"""Public recursive TOML synchronization without replacing authored source.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from copy import deepcopy

import pytest

from tests import t, tm, u


class TestsFlextCliTomlDocumentSync:
    """Preserve native document structure while applying declared values."""

    @staticmethod
    @pytest.mark.parametrize(
        "source",
        [
            (
                "# document\n"
                "[project]\nname = 'demo' # name\n"
                'description = """first\n[tool.uv]\nlast"""\n'
                "[build-system]\nrequires = ['hatchling']\n"
                "[project.optional-dependencies]\nextra = ['pkg'] # extra\n"
            ),
            (
                'settings = { "literal.key" = " keep ", active = true } # inline\n'
                "[[indexes]] # first\nname = 'private'\n"
                "[[indexes]] # second\nname = 'other'\n"
            ),
        ],
    )
    def test_equal_values_preserve_document_bytes(source: str) -> None:
        """Equal scalars, multiline strings, inline tables and AoT keep trivia."""
        document = tm.not_none(u.Cli.toml_parse_text(source))
        payload = tm.not_none(u.Cli.toml_as_mapping(document))

        u.Cli.toml_sync_document_values(document, payload, prune=True)

        tm.that(u.Cli.toml_dumps(document), eq=source)

    @staticmethod
    def test_sync_updates_out_of_order_values_in_original_document() -> None:
        """Nested changes reach every real fragment and keep unrelated source."""
        source = (
            "[tool.uv]\n"
            'link-mode = "copy" # linking\n'
            "environments = [\n"
            '  "old", # environment\n'
            "]\n"
            "[project]\nname = 'demo' # project\n"
            "[tool.uv.sources]\n"
            'vendor = { path = "vendor/client", editable = true } # source\n'
        )
        document = tm.not_none(u.Cli.toml_parse_text(source))
        payload: t.JsonMapping = {
            "tool": {"uv": {"link-mode": "clone", "environments": ["new"]}},
        }

        u.Cli.toml_sync_document_values(document, payload)
        rendered = u.Cli.toml_dumps(document)

        tm.that(
            rendered,
            eq=source.replace('"copy"', '"clone"').replace('"old"', '"new"'),
        )
        u.Cli.toml_sync_document_values(document, payload)
        tm.that(u.Cli.toml_dumps(document), eq=rendered)

    @staticmethod
    def test_sync_changes_inline_values_without_replacing_the_table() -> None:
        """A changed inline child retains its siblings, quoted keys and comment."""
        source = (
            'settings = { "literal.key" = "old", keep = \'literal\' } # inline\n'
        )
        document = tm.not_none(u.Cli.toml_parse_text(source))

        u.Cli.toml_sync_document_values(
            document,
            {"settings": {"literal.key": "new"}},
        )

        tm.that(u.Cli.toml_dumps(document), eq=source.replace('"old"', '"new"'))

    @staticmethod
    @pytest.mark.parametrize("prune", [False, True])
    def test_sync_prunes_only_when_requested(prune: bool) -> None:
        """Remove absent root, fragmented and inline keys only for exact sync."""
        source = (
            "obsolete = true\n"
            "[tool.uv]\n"
            'link-mode = "copy" # linking\n'
            "retired = true\n"
            "[project]\nname = 'demo' # project\n"
            "[tool.uv.sources]\n"
            'vendor = { path = "vendor/client", editable = true, retired = true }'
            " # source\n"
        )
        document = tm.not_none(u.Cli.toml_parse_text(source))
        payload: t.JsonDict = {
            "project": {"name": "demo"},
            "tool": {
                "uv": {
                    "link-mode": "clone",
                    "sources": {
                        "vendor": {"path": "vendor/client", "editable": True},
                    },
                },
            },
        }
        original_payload = deepcopy(payload)

        u.Cli.toml_sync_document_values(document, payload, prune=prune)
        rendered = u.Cli.toml_dumps(document)
        tm.that(payload, eq=original_payload)
        tm.that(rendered, has="[project]\nname = 'demo' # project\n")
        tm.that(rendered, has="# linking")
        tm.that(rendered, has="# source")
        if prune:
            tm.that(tm.ok(u.Cli.toml_mapping_from_text_result(rendered)), eq=payload)
        else:
            tm.that(rendered, eq=source.replace('"copy"', '"clone"'))
        u.Cli.toml_sync_document_values(document, payload, prune=prune)
        tm.that(u.Cli.toml_dumps(document), eq=rendered)

    @staticmethod
    @pytest.mark.parametrize(
        ("source", "payload"),
        [
            ("", {"values": []}),
            ("values = [1]\n", {"values": ["1"]}),
        ],
    )
    def test_sync_installs_arrays_with_the_declared_values(
        source: str,
        payload: t.JsonMapping,
    ) -> None:
        """Empty and string arrays cannot disappear through scalar normalization."""
        document = tm.not_none(u.Cli.toml_parse_text(source))

        u.Cli.toml_sync_document_values(document, payload, prune=True)

        tm.that(u.Cli.toml_mapping_from_text(u.Cli.toml_dumps(document)), eq=payload)

    @staticmethod
    @pytest.mark.parametrize("prune", [False, True])
    def test_invalid_payload_fails_before_mutating_source(prune: bool) -> None:
        """Native null rejection precedes both updates and removal of absent keys."""
        source = 'name = "old" # name\nretained = true\n'
        document = tm.not_none(u.Cli.toml_parse_text(source))

        with u.Tests.raises(TypeError, match="TOML does not support null values"):
            u.Cli.toml_sync_document_values(
                document,
                {"name": "new", "invalid": None},
                prune=prune,
            )

        tm.that(u.Cli.toml_dumps(document), eq=source)

    @staticmethod
    @pytest.mark.parametrize(
        ("source", "payload"),
        [
            (
                "[section.first]\nobsolete = true\n"
                "[unrelated]\nkeep = 'value'\n"
                '[section]\nvalue = "old" # retained\n',
                {"section": {"value": "new"}, "unrelated": {"keep": "value"}},
            ),
            (
                "[tool.uv.first]\nobsolete = true\n"
                "[project]\nname = 'demo'\n"
                "[tool.uv.second]\nobsolete = true\n"
                "[unrelated]\nkeep = 'value'\n"
                '[tool.uv]\nvalue = "old" # retained\n',
                {
                    "project": {"name": "demo"},
                    "unrelated": {"keep": "value"},
                    "tool": {"uv": {"value": "new"}},
                },
            ),
        ],
    )
    def test_prune_refreshes_fragmented_views_before_later_mutations(
        source: str,
        payload: t.JsonMapping,
    ) -> None:
        """Deleting earlier fragments cannot invalidate a later write or deletion."""
        document = tm.not_none(u.Cli.toml_parse_text(source))

        u.Cli.toml_sync_document_values(document, payload, prune=True)
        rendered = u.Cli.toml_dumps(document)

        tm.that(tm.ok(u.Cli.toml_mapping_from_text_result(rendered)), eq=payload)
        tm.that(rendered, has="# retained")
        u.Cli.toml_sync_document_values(document, payload, prune=True)
        tm.that(u.Cli.toml_dumps(document), eq=rendered)
