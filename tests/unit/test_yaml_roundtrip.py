"""Behavioral tests for round-trip YAML helpers exposed via ``u.Cli``.

Covers the comment/quote-preserving round-trip contract (load/dump, plain
conversion, scalar normalization, anchor clearing, comment editing, and
order-preserving overlays) through the published ``u.Cli`` surface. Every
assertion checks observable behavior: ``r[T]`` outcomes, dumped text, and
tree state read back through the public API.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING, cast

import flext_infra
import pytest
from ruamel.yaml.comments import CommentedMap, CommentedSeq
from ruamel.yaml.error import YAMLError
from ruamel.yaml.representer import RepresenterError

import tests
from tests import c, t

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliYamlRoundtripLoad:
    """Load/dump round-trip contract of ``u.Cli.yaml_roundtrip_*``."""

    @staticmethod
    def test_empty_yaml_stream_contains_no_documents() -> None:
        """An empty stream is data, distinct from an explicit null document."""
        tests.tm.that(
            tests.tm.ok(tests.u.Cli.yaml_parse_documents("# no documents\n")),
            empty=True,
        )

    @staticmethod
    def test_mapping_document_stream_preserves_order_and_literal_markers() -> None:
        """Document markers inside scalar content never split that content."""
        documents = tests.tm.ok(
            tests.u.Cli.yaml_parse_documents(
                "id: first\ncontent: |\n  ---\n  retained\n"
                '--- # document boundary\nid: second\ncontent: "---"\n'
            )
        )
        tests.tm.that(
            documents,
            eq=(
                {"id": "first", "content": "---\nretained\n"},
                {"id": "second", "content": "---"},
            ),
        )

    @staticmethod
    @pytest.mark.parametrize(
        "suffix",
        ["id: second\nid: contradictory\n", "items: [\n"],
    )
    def test_document_stream_rejects_the_first_bad_document(suffix: str) -> None:
        """A valid prefix never turns a broken stream into partial success."""
        outcome = tests.u.Cli.yaml_parse_documents("id: first\n---\n" + suffix)
        tests.tm.fail(outcome, has="YAML parse error")
        tests.tm.not_none(outcome.exception)

    @staticmethod
    def test_document_stream_requires_each_root_to_be_a_mapping() -> None:
        """A scalar document remains a validation failure after a valid map."""
        outcome = tests.u.Cli.yaml_parse_documents("id: first\n---\n- scalar\n")
        tests.tm.fail(outcome, has="YAML validation error")
        tests.tm.not_none(outcome.exception)

    @staticmethod
    def test_load_missing_file_fails(tmp_path: Path) -> None:
        """Verify that load missing file fails."""
        result = tests.u.Cli.yaml_roundtrip_load(tmp_path / "absent.yaml")

        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="not found")

    @staticmethod
    def test_load_map_text_rejects_sequence_root() -> None:
        """Verify that load map text rejects sequence root."""
        result = tests.u.Cli.yaml_roundtrip_load_map_text("- a\n- b\n")

        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="must be a mapping")

    @staticmethod
    def test_invalid_yaml_fails_loud() -> None:
        """Verify that invalid yaml fails loud."""
        result = tests.u.Cli.yaml_roundtrip_load_map_text("a: [unclosed\n")

        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)

    @staticmethod
    def test_load_map_text_preserves_native_parse_failure() -> None:
        """Malformed mapping input keeps its native cause through unwrap."""
        result = tests.u.Cli.yaml_roundtrip_load_map_text("a: [unclosed\n")

        tests.tm.fail(result, has="YAML parse error")
        with pytest.raises(YAMLError) as caught:
            result.unwrap()
        tests.tm.that(caught.value is result.exception, eq=True)

    @staticmethod
    def test_dump_text_preserves_native_representer_failure() -> None:
        """An unsupported mapping value keeps its native serialization cause."""
        result = tests.u.Cli.yaml_roundtrip_dump_text(
            CommentedMap({"unsupported": object()})
        )

        tests.tm.fail(result, has="YAML dump error")
        with pytest.raises(RepresenterError) as caught:
            result.unwrap()
        tests.tm.that(caught.value is result.exception, eq=True)

    @staticmethod
    def test_load_text_empty_document_fails_without_exception() -> None:
        """Verify that load text empty document fails without exception."""
        for text in ("", "# only a comment\n", "---\n", "~\n"):
            result = tests.u.Cli.yaml_roundtrip_load_map_text(text)

            tests.tm.fail(result)
            tests.tm.that(result.error, none=False)
            tests.tm.that(result.error, has="empty")

    @staticmethod
    def test_load_empty_document_fails_without_exception(tmp_path: Path) -> None:
        """Verify that load empty document fails without exception."""
        path = tmp_path / "comments.yaml"
        path.write_text("# header comment\n# another\n", encoding="utf-8")

        result = tests.u.Cli.yaml_roundtrip_load(path)

        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="empty")

    @staticmethod
    def test_load_map_text_empty_document_fails_without_exception() -> None:
        """Verify that load map text empty document fails without exception."""
        result = tests.u.Cli.yaml_roundtrip_load_map_text("# comment only\n")

        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)

    @staticmethod
    def test_yaml_parse_empty_document_fails_without_exception() -> None:
        """Verify that yaml parse empty document fails without exception."""
        result = tests.u.Cli.yaml_parse("# comment only\n")

        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_roundtrip_load_text_is_thread_safe() -> None:
        """Verify that roundtrip load text is thread safe."""
        documents = [
            (
                f"# document {index}\n"
                f"root{index}:\n"
                f"  name: service-{index}\n"
                f"  replicas: {index}\n"
                f"  tags:\n"
                f"    - alpha-{index}\n"
                f"    - beta-{index}\n"
            )
            for index in range(8)
        ]
        failures: list[BaseException] = []

        def parse_repeatedly(document: str) -> None:
            for _ in range(250):
                try:
                    result = tests.u.Cli.yaml_roundtrip_load_map_text(document)
                    if result.failure:
                        failures.append(ValueError(result.error))
                        break
                    result.unwrap()
                except c.CATCHABLE_RUNTIME_EXCEPTIONS as exc:
                    failures.append(exc)
                    break

        with ThreadPoolExecutor(max_workers=len(documents)) as pool:
            list(pool.map(parse_repeatedly, documents))

        tests.tm.that(failures, eq=[])

    @staticmethod
    def test_repeated_roundtrips_never_rescan_ruamel_plug_ins() -> None:
        """Round-trip loads and dumps reuse the process-wide plug-in discovery.

        ``glob.glob`` raises the ``glob.glob`` audit event for every scan, so
        the real directory scans are observed without replacing any owner.
        """
        tests.tm.ok(tests.u.Cli.yaml_roundtrip_load_map_text("warm: up\n"))
        scans: list[str] = []
        observing = [True]

        def observe(event: str, args: tuple[object, ...]) -> None:
            if observing[0] and event == "glob.glob":
                scans.append(str(args[0]))

        sys.addaudithook(observe)
        try:
            for index in range(5):
                tree = tests.tm.ok(
                    tests.u.Cli.yaml_roundtrip_load_map_text(f"key: {index}\n")
                )
                tests.tm.that(
                    tests.tm.ok(tests.u.Cli.yaml_roundtrip_dump_text(tree)), has="key:"
                )
        finally:
            observing[0] = False

        tests.tm.that([scan for scan in scans if "__plug_in__" in scan], eq=[])


class TestsFlextCliYamlRoundtripConvert:
    """Plain<->commented conversion contract of ``u.Cli``."""

    @staticmethod
    def test_to_plain_unwraps_commented_tree() -> None:
        """Verify that to plain unwraps commented tree."""
        node = tests.u.Cli.yaml_roundtrip_load_map_text("a:\n  b: 1\n").unwrap()

        plain = tests.u.Cli.yaml_to_plain(node)

        tests.tm.that(plain, eq={"a": {"b": 1}})
        tests.tm.ok(type(plain) is dict)

    @staticmethod
    def test_deep_to_commented_wraps_plain_mapping() -> None:
        """Verify that deep to commented wraps plain mapping."""
        data: t.Cli.YamlValue = {"a": [1, "x"], "b": {"c": True}}

        node = tests.u.Cli.yaml_deep_to_commented(data)

        tests.tm.that(node, is_=CommentedMap)
        node_map = cast("Mapping[str, t.Cli.YamlValue]", node)
        tests.tm.that(node_map["a"], is_=CommentedSeq)
        expected: t.JsonMapping = {"a": [1, "x"], "b": {"c": True}}
        tests.tm.that(
            cast("dict[str, object]", tests.u.Cli.yaml_to_plain(node)),
            eq=cast("dict[str, object]", expected),
        )

    @staticmethod
    def test_deep_to_commented_quotes_yaml_11_tokens() -> None:
        """Verify that deep to commented quotes yaml 11 tokens."""
        node = tests.u.Cli.yaml_deep_to_commented({
            "flag": c.ParserBooleanToken.YES,
            "name": "web",
        })

        dumped = tests.u.Cli.yaml_roundtrip_dump_text(node).unwrap()

        tests.tm.that(dumped, has=f'flag: "{c.ParserBooleanToken.YES}"')
        tests.tm.that(dumped, has="name: web")

    @staticmethod
    def test_deep_to_commented_multiline_uses_literal_style() -> None:
        """Verify that deep to commented multiline uses literal style."""
        node = tests.u.Cli.yaml_deep_to_commented({"script": "line1\nline2\n"})

        dumped = tests.u.Cli.yaml_roundtrip_dump_text(node).unwrap()

        tests.tm.that(dumped, has="script: |")
        tests.tm.that(dumped, has="line1")
        tests.tm.that(dumped, has="line2")

    @staticmethod
    def test_is_sequence_keeps_strings_scalar() -> None:
        """Verify that is sequence keeps strings scalar."""
        seq = tests.u.Cli.yaml_roundtrip_load_map_text(
            "seq: [1]\nscalar: abc\n"
        ).unwrap()["seq"]
        scalar = tests.u.Cli.yaml_roundtrip_load_map_text(
            "seq: [1]\nscalar: abc\n"
        ).unwrap()["scalar"]

        tests.tm.ok(tests.u.Cli.yaml_is_sequence(seq))
        tests.tm.ok(tests.u.Cli.yaml_is_sequence(CommentedSeq([1])))
        tests.tm.fail(tests.u.Cli.yaml_is_sequence(scalar))
        tests.tm.fail(tests.u.Cli.yaml_is_sequence(None))


class TestsFlextCliYamlScalars:
    """Scalar normalization contract (ruamel subclasses -> builtins)."""

    @staticmethod
    def test_plain_str_unwraps_ruamel_subclass() -> None:
        """Verify that plain str unwraps ruamel subclass."""
        node = tests.u.Cli.yaml_roundtrip_load_map_text('k: "quoted"\n').unwrap()
        node_map = cast("Mapping[str, t.Cli.YamlScalar]", node)
        value = node_map["k"]

        plain = tests.u.Cli.yaml_plain_str(value)

        tests.tm.that(value, is_=str)
        tests.tm.ok(type(value) is not str)
        tests.tm.that(plain, eq="quoted")
        tests.tm.ok(type(plain) is str)

    @staticmethod
    def test_plain_int_float_bool_unwrap_subclasses() -> None:
        """Verify that plain int float bool unwrap subclasses."""
        node = tests.u.Cli.yaml_roundtrip_load_map_text(
            "i: 3\nf: 1.5\nb: true\n"
        ).unwrap()
        node_map = cast("Mapping[str, t.Cli.YamlScalar]", node)

        plain_int = tests.u.Cli.yaml_plain_int(cast("int", node_map["i"]))
        plain_float = tests.u.Cli.yaml_plain_float(cast("float", node_map["f"]))
        plain_bool = tests.u.Cli.yaml_plain_bool(node_map["b"])

        tests.tm.that(plain_int, eq=3)
        tests.tm.ok(type(plain_int) is int)
        tests.tm.ok(plain_float == flext_infra.FlextInfraTestRunner.nodes.approx(1.5))
        tests.tm.ok(plain_bool)


class TestsFlextCliYamlAnchors:
    """Anchor handling contract of ``u.Cli.yaml_clear_anchors``."""

    @staticmethod
    def test_clear_anchors_strips_anchor_definitions() -> None:
        """Verify that clear anchors strips anchor definitions."""
        node = tests.u.Cli.yaml_roundtrip_load_map_text(
            "base: &base\n  a: 1\nuse: *base\n",
        ).unwrap()

        tests.u.Cli.yaml_clear_anchors(node)
        dumped = tests.u.Cli.yaml_roundtrip_dump_text(node).unwrap()

        tests.tm.that(dumped, lacks="&base")
        tests.tm.that(dumped, lacks="*base")
        tests.tm.that(
            tests.u.Cli.yaml_to_plain(node), eq={"base": {"a": 1}, "use": {"a": 1}}
        )


class TestsFlextCliYamlComments:
    """Comment transfer and pre-key comment contract."""

    @staticmethod
    def test_add_pre_key_comment_is_idempotent() -> None:
        """Verify that add pre key comment is idempotent."""
        node = tests.u.Cli.yaml_roundtrip_load_map_text("a: 1\n").unwrap()

        tests.u.Cli.yaml_add_pre_key_comment(node, "a", "# origin: subchart")
        tests.u.Cli.yaml_add_pre_key_comment(node, "a", "# origin: subchart\n")
        dumped = tests.u.Cli.yaml_roundtrip_dump_text(node).unwrap()

        tests.tm.that(dumped.count("origin: subchart"), eq=1)

    @staticmethod
    def test_has_key_comment_matches_inserted_text() -> None:
        """Verify that has key comment matches inserted text."""
        node = tests.u.Cli.yaml_roundtrip_load_map_text("a: 1\n").unwrap()

        tests.u.Cli.yaml_add_pre_key_comment(node, "a", "# hello")

        tests.u.Cli.yaml_add_pre_key_comment(node, "a", "# hello\n")
        dumped = tests.u.Cli.yaml_roundtrip_dump_text(node).unwrap()
        tests.tm.that(dumped.count("# hello"), eq=1)
        tests.tm.that(dumped.count("# other"), eq=0)

    @staticmethod
    def test_force_block_style_renders_block() -> None:
        """Verify that force block style renders block."""
        node = tests.u.Cli.yaml_deep_to_commented({"a": {"b": 1}})

        tests.u.Cli.yaml_force_block_style(node)
        dumped = tests.u.Cli.yaml_roundtrip_dump_text(node).unwrap()

        tests.tm.that(dumped, has="a:\n")
        tests.tm.that(dumped, has="  b: 1")
        tests.tm.that(dumped, lacks="{b:")

    @staticmethod
    def test_deep_copy_comments_between_trees() -> None:
        """Verify that deep copy comments between trees."""
        src = tests.u.Cli.yaml_roundtrip_load_map_text("# doc\na: 1\n").unwrap()
        dst = tests.u.Cli.yaml_deep_to_commented({"a": 2})

        tests.u.Cli.yaml_deep_copy_comments(src, dst)
        dumped = tests.u.Cli.yaml_roundtrip_dump_text(dst).unwrap()

        tests.tm.that(dumped, has="# doc")

    @staticmethod
    def test_copy_key_comment_keeps_inline_and_pre_key_comments() -> None:
        """A key copied into a reordered map keeps both of its own comments."""
        source = tests.u.Cli.yaml_roundtrip_load_map_text(
            "a: 1\nb: 2  # inline b\nc: 3\n",
        ).unwrap()
        tests.u.Cli.yaml_add_pre_key_comment(source, "b", "# before b")
        target = CommentedMap()

        for key, value in (("c", 3), ("b", 2), ("a", 1)):
            target[key] = value
            tests.u.Cli.yaml_copy_key_comment(source, key, target)
        dumped = tests.u.Cli.yaml_roundtrip_dump_text(target).unwrap()

        tests.tm.that(dumped, eq="c: 3\n# before b\nb: 2  # inline b\na: 1\n")


class TestsFlextCliYamlEdit:
    """In-place edit and overlay contract."""

    @staticmethod
    def test_overlay_preserving_order_keeps_base_order() -> None:
        """Verify that overlay preserving order keeps base order."""
        base = tests.u.Cli.yaml_roundtrip_load_map_text("a: 1\nb: 2\n").unwrap()
        base_map = cast("Mapping[str, t.Cli.YamlScalar]", base)

        tests.u.Cli.yaml_overlay_preserving_order(base, {"b": 20, "c": 30})

        tests.tm.that(list(base_map.keys()), eq=["a", "b", "c"])
        tests.tm.that(base_map["b"], eq=20)
        tests.tm.that(base_map["c"], eq=30)

    @staticmethod
    def test_update_value_inplace_preserves_comments() -> None:
        """Verify that update value inplace preserves comments."""
        node = tests.u.Cli.yaml_roundtrip_load_map_text("# note\na: 1\n").unwrap()

        tests.u.Cli.yaml_overlay_preserving_order(node, {"a": 99})
        dumped = tests.u.Cli.yaml_roundtrip_dump_text(node).unwrap()

        tests.tm.that(dumped, has="# note")
        tests.tm.that(dumped, has="a: 99")
