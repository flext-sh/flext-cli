"""Public recursive TOML synchronization without replacing authored source.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from copy import deepcopy

import pytest
from flext_infra import FlextInfraTestRunner
from tomlkit.items import Array, Float, InlineTable, Integer, Table

from tests import m, t, tm, u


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
        source = 'settings = { "literal.key" = "old", keep = \'literal\' } # inline\n'
        document = tm.not_none(u.Cli.toml_parse_text(source))

        u.Cli.toml_sync_document_values(
            document,
            {"settings": {"literal.key": "new"}},
        )

        tm.that(u.Cli.toml_dumps(document), eq=source.replace('"old"', '"new"'))

    @staticmethod
    @pytest.mark.parametrize("prune", [False, True])
    def test_sync_prunes_only_when_requested(*, prune: bool) -> None:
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
            tm.that(
                tm.ok(u.Cli.toml_mapping_from_text_result(rendered)),
                eq=payload,
            )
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

        tm.that(
            u.Cli.toml_mapping_from_text(u.Cli.toml_dumps(document)),
            eq=payload,
        )

    @staticmethod
    @pytest.mark.parametrize("prune", [False, True])
    def test_invalid_payload_fails_before_mutating_source(*, prune: bool) -> None:
        """Native null rejection precedes both updates and removal of absent keys."""
        source = 'name = "old" # name\nretained = true\n'
        document = tm.not_none(u.Cli.toml_parse_text(source))

        with FlextInfraTestRunner.nodes.raises(
            TypeError, match="TOML does not support null values"
        ):
            u.Cli.toml_sync_document_values(
                document,
                {"name": "new", "invalid": None},
                prune=prune,
            )

        tm.that(u.Cli.toml_dumps(document), eq=source)

    @staticmethod
    @pytest.mark.parametrize("prune", [False, True])
    def test_non_json_payload_fails_before_mutating_source(*, prune: bool) -> None:
        """A native TOML timestamp cannot pass the public JSON payload boundary."""
        source = 'name = "old" # name\nretained = true\n'
        document = tm.not_none(u.Cli.toml_parse_text(source))
        payload_source = 'name = "new"\nstamp = 2026-01-01T00:00:00\n'
        payload = tm.not_none(u.Cli.toml_parse_text(payload_source))

        with FlextInfraTestRunner.nodes.raises(m.ValidationError) as error:
            u.Cli.toml_sync_document_values(document, payload, prune=prune)

        tm.that(error.value.errors()[0]["loc"], eq=("stamp",))
        tm.that(error.value.errors()[0]["type"], eq="invalid-json-value")
        tm.that(u.Cli.toml_dumps(document), eq=source)
        tm.that(u.Cli.toml_dumps(payload), eq=payload_source)

    @staticmethod
    @pytest.mark.parametrize("prune", [False, True])
    @pytest.mark.parametrize(
        "source",
        [
            (
                'outside = "keep" # outside\n'
                "[settings] # selected\n"
                'value = "old"\nobsolete = true\n'
            ),
            (
                'outside = "keep" # outside\n'
                'settings = { value = "old", obsolete = true } # selected\n'
            ),
        ],
        ids=("table", "inline-table"),
    )
    def test_sync_table_roots_mutates_the_containing_document(
        source: str, *, prune: bool
    ) -> None:
        """Stable Table and InlineTable roots update the real parent document."""
        document = tm.not_none(u.Cli.toml_parse_text(source))
        root = tm.not_none(u.Cli.toml_item_child(document, "settings"))
        assert isinstance(root, Table | InlineTable)
        expected: t.JsonMapping = {
            "outside": "keep",
            "settings": (
                {"value": "new"} if prune else {"value": "new", "obsolete": True}
            ),
        }

        u.Cli.toml_sync_document_values(root, {"value": "new"}, prune=prune)
        rendered = u.Cli.toml_dumps(document)

        tm.that(
            tm.ok(u.Cli.toml_mapping_from_text_result(rendered)),
            eq=expected,
        )
        tm.that(rendered, has="# outside")
        tm.that(rendered, has="# selected")
        u.Cli.toml_sync_document_values(root, {"value": "new"}, prune=prune)
        tm.that(u.Cli.toml_dumps(document), eq=rendered)

    @staticmethod
    @pytest.mark.parametrize(
        ("source", "payload"),
        [
            (
                (
                    "[section.first]\nobsolete = true\n"
                    "[unrelated]\nkeep = 'value'\n"
                    '[section]\nvalue = "old" # retained\n'
                ),
                {"section": {"value": "new"}, "unrelated": {"keep": "value"}},
            ),
            (
                (
                    "[tool.uv.first]\nobsolete = true\n"
                    "[project]\nname = 'demo'\n"
                    "[tool.uv.second]\nobsolete = true\n"
                    "[unrelated]\nkeep = 'value'\n"
                    '[tool.uv]\nvalue = "old" # retained\n'
                ),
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

    @staticmethod
    def test_sync_distinguishes_boolean_integer_and_float_values() -> None:
        """Numerically equal scalars still require the declared TOML type."""
        document = tm.not_none(u.Cli.toml_parse_text("enabled = true\namount = 1\n"))

        u.Cli.toml_sync_document_values(
            document,
            {"enabled": 1, "amount": 1.0},
        )

        tm.that(document.item("enabled"), is_=Integer)
        tm.that(document.item("amount"), is_=Float)
        tm.that(
            u.Cli.toml_dumps(document),
            eq="enabled = 1\namount = 1.0\n",
        )

    @staticmethod
    def test_sync_distinguishes_nested_mapping_and_array_types() -> None:
        """Nested mappings and arrays cannot hide boolean or numeric type changes."""
        document = tm.not_none(
            u.Cli.toml_parse_text(
                "values = [true, 1]\n"
                "nodes = [{enabled = true, amount = 1}]\n"
                "[section]\nenabled = true\n"
                "[section.nested]\namount = 1\n"
            )
        )
        payload: t.JsonMapping = {
            "values": [1, 1.0],
            "nodes": [{"enabled": 1, "amount": 1.0}],
            "section": {"enabled": 1, "nested": {"amount": 1.0}},
        }

        u.Cli.toml_sync_document_values(document, payload)
        rendered = u.Cli.toml_dumps(document)

        values = document.item("values")
        assert isinstance(values, Array)
        tm.that(values.item(0), is_=Integer)
        tm.that(values.item(1), is_=Float)
        parsed = tm.ok(u.Cli.toml_mapping_from_text_result(rendered))
        nodes = parsed["nodes"]
        assert isinstance(nodes, list)
        node = nodes[0]
        assert isinstance(node, dict)
        tm.that(type(node["enabled"]), eq=int)
        tm.that(type(node["amount"]), eq=float)
        section = tm.not_none(u.Cli.toml_table_child(document, "section"))
        nested = tm.not_none(u.Cli.toml_table_child(section, "nested"))
        tm.that(section.item("enabled"), is_=Integer)
        tm.that(nested.item("amount"), is_=Float)
        u.Cli.toml_sync_document_values(document, payload)
        tm.that(u.Cli.toml_dumps(document), eq=rendered)

    @staticmethod
    @pytest.mark.parametrize("prune", [False, True])
    @pytest.mark.parametrize(
        ("source_value", "value"),
        [("true", 1), ("1", 1.0)],
        ids=("boolean-to-integer", "integer-to-float"),
    )
    def test_sync_distinguishes_types_in_dotted_inline_tables(
        source_value: str,
        value: float,
        *,
        prune: bool,
    ) -> None:
        """Dotted inline views cannot hide numerically equal kind changes."""
        document = tm.not_none(
            u.Cli.toml_parse_text(f"x = {{a.b.c = {source_value}, a.b.d = 2}}\n")
        )
        payload: t.JsonMapping = {"x": {"a": {"b": {"c": value, "d": 2}}}}

        u.Cli.toml_sync_document_values(document, payload, prune=prune)
        rendered = u.Cli.toml_dumps(document)
        parsed = tm.ok(u.Cli.toml_mapping_from_text_result(rendered))

        tm.that(parsed, eq=payload)
        inline = parsed["x"]
        assert isinstance(inline, dict)
        namespace = inline["a"]
        assert isinstance(namespace, dict)
        nested = namespace["b"]
        assert isinstance(nested, dict)
        tm.that(type(nested["c"]), eq=type(value))
        u.Cli.toml_sync_document_values(document, payload, prune=prune)
        tm.that(u.Cli.toml_dumps(document), eq=rendered)

    @staticmethod
    def test_prune_nested_dotted_inline_key_preserves_valid_toml() -> None:
        """Deleting one dotted child preserves its real sibling in the document."""
        document = tm.not_none(u.Cli.toml_parse_text("x = {a.b.c = 1, a.b.d = 2}\n"))
        payload: t.JsonMapping = {"x": {"a": {"b": {"d": 2}}}}

        u.Cli.toml_sync_document_values(document, payload, prune=True)
        rendered = u.Cli.toml_dumps(document)

        tm.that(tm.ok(u.Cli.toml_mapping_from_text_result(rendered)), eq=payload)
        u.Cli.toml_sync_document_values(document, payload, prune=True)
        tm.that(u.Cli.toml_dumps(document), eq=rendered)

    @staticmethod
    @pytest.mark.parametrize(
        ("source", "expected"),
        [
            (
                (
                    "[y.y.b]\nc = 1\n"
                    "[y]\nd = +1 # signed sibling\n"
                    "inline = { first = +1, second = 0x2 } # inline sibling\n"
                    "[y.b] # table sibling\ne = 0x2 # hex sibling\n"
                    "[y.y]\n"
                ),
                (
                    "[y]\nd = +1 # signed sibling\n"
                    "inline = { first = +1, second = 0x2 } # inline sibling\n"
                    "y = 1\n\n"
                    "[y.b] # table sibling\ne = 0x2 # hex sibling\n"
                ),
            ),
            (
                (
                    "[y]\ny = { retired = 1 }\n"
                    "d = +1 # signed sibling\n"
                    "inline = { first = +1, second = 0x2 } # inline sibling\n"
                    "[other]\nkeep = true # other table\n"
                    "[y.b] # table sibling\ne = 0x2 # hex sibling\n"
                ),
                (
                    "[y]\nd = +1 # signed sibling\n"
                    "inline = { first = +1, second = 0x2 } # inline sibling\n"
                    "y = 1\n"
                    "[other]\nkeep = true # other table\n"
                    "[y.b] # table sibling\ne = 0x2 # hex sibling\n"
                ),
            ),
        ],
        ids=("table-child", "inline-child"),
    )
    def test_replacing_fragmented_child_preserves_native_siblings(
        source: str,
        expected: str,
    ) -> None:
        """Replace a child without changing sibling bytes, style or order."""
        document = tm.not_none(u.Cli.toml_parse_text(source))

        u.Cli.toml_sync_document_values(document, {"y": {"y": 1}})
        rendered = u.Cli.toml_dumps(document)

        tm.that(rendered, eq=expected)
        tm.that(
            tm.ok(u.Cli.toml_mapping_from_text_result(rendered))["y"],
            eq={
                "y": 1,
                "d": 1,
                "inline": {"first": 1, "second": 2},
                "b": {"e": 2},
            },
        )
        u.Cli.toml_sync_document_values(document, {"y": {"y": 1}})
        tm.that(u.Cli.toml_dumps(document), eq=rendered)
