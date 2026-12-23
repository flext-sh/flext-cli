"""Behavior contract for the ADR-005 flext-cli universal engine.

Covers ``u.Cli.template_render`` (Jinja2, StrictUndefined, sandboxed),
``u.Cli.config_load`` (multi-format, reuses core
``u.config_env_override``), and ``u.Cli.schema_validate`` (JSON Schema).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
from pathlib import Path
from types import MappingProxyType

import pytest

from tests import c, config, m, t, tm, u


class TestsFlextCliConfigEngine:
    """Group the TestsFlextCliConfigEngine test behavior."""

    @staticmethod
    def test_process_isolation_yaml_arrays_validate_against_current_owner() -> None:
        """Native YAML lists become strict tuples without parameterized isinstance."""
        current = config.ProcessIsolation
        restored = type(config).model_validate({
            **config.model_dump(),
            "ProcessIsolation": {
                "compiler_resource_parts": list(current.compiler_resource_parts),
                "denied_syscalls": list(current.denied_syscalls),
            },
        })
        tm.that(
            restored.ProcessIsolation.compiler_resource_parts,
            eq=current.compiler_resource_parts,
        )
        tm.that(restored.ProcessIsolation.denied_syscalls, eq=current.denied_syscalls)

    @staticmethod
    def test_template_render_ok(tmp_path: Path) -> None:
        """Verify that template render ok."""
        tpl = tmp_path / "greeting.j2"
        tpl.write_text("port={{ server.port }}\n", encoding="utf-8")
        server = m.Tests.TemplateServer(port=8080)
        context = m.Tests.TemplateServerContext(server=server)
        result = u.Cli.template_render(tpl, context)
        tm.ok(result)
        tm.that(result.unwrap(), eq="port=8080\n")

    @staticmethod
    def test_template_render_reuses_one_environment_per_directory(
        tmp_path: Path,
    ) -> None:
        """Render the same directory repeatedly through a single Jinja engine."""
        # Why: building a SandboxedEnvironment per render discards Jinja's
        # bytecode cache, so every call recompiles the template source.
        tpl = tmp_path / "greeting.j2"
        tpl.write_text("port={{ server.port }}\n", encoding="utf-8")
        context = m.Tests.TemplateServerContext(server=m.Tests.TemplateServer(port=1))
        tm.ok(u.Cli.template_render(tpl, context))
        first = u.Cli.template_environment(tmp_path)
        second = u.Cli.template_environment(tmp_path)
        tm.ok(first is second)
        other = u.Cli.template_environment(tmp_path / "nested")
        tm.fail(first is other)

    @staticmethod
    @pytest.mark.parametrize("included", [False, True])
    def test_template_render_observes_source_edits(
        tmp_path: Path,
        *,
        included: bool,
    ) -> None:
        """Serve edited template source instead of a stale compiled body."""
        tpl = tmp_path / "greeting.j2"
        source = tmp_path / "included.j2" if included else tpl
        if included:
            tpl.write_text('{% include "included.j2" %}', encoding="utf-8")
        source.write_text("port={{ server.port }}\n", encoding="utf-8")
        context = m.Tests.TemplateServerContext(server=m.Tests.TemplateServer(port=42))
        tm.that(u.Cli.template_render(tpl, context).unwrap(), eq="port=42\n")
        initial = source.stat()
        source.write_text("PORT={{ server.port }}\n", encoding="utf-8")
        os.utime(source, ns=(initial.st_atime_ns, initial.st_mtime_ns))
        tm.that(source.stat().st_size, eq=initial.st_size)
        tm.that(source.stat().st_mtime_ns, eq=initial.st_mtime_ns)
        tm.that(u.Cli.template_render(tpl, context).unwrap(), eq="PORT=42\n")

    @staticmethod
    def test_authenticated_template_render_snapshots_imported_bytes(
        tmp_path: Path,
    ) -> None:
        """Render a template and its import only from authenticated snapshots."""
        macro = tmp_path / "macro.j2"
        macro.write_text(
            "{% macro endpoint(server) -%}port={{ server.port }}{%- endmacro %}",
            encoding="utf-8",
        )
        template = tmp_path / "greeting.j2"
        template.write_text(
            '{% from "macro.j2" import endpoint -%}{{ endpoint(server) }}\n',
            encoding="utf-8",
        )
        context = m.Tests.TemplateServerContext(server=m.Tests.TemplateServer(port=42))

        result = u.Cli.template_render_authenticated(template, context)

        tm.ok(result)
        rendered = result.unwrap()
        tm.that(rendered.rendered, eq="port=42\n")
        tm.that(
            tuple(state.path for state in rendered.source_states),
            eq=(template, macro),
        )
        tm.that(
            tuple(state.content for state in rendered.source_states),
            eq=(template.read_bytes(), macro.read_bytes()),
        )

    @staticmethod
    def test_captured_template_render_uses_original_dependency_bytes(
        tmp_path: Path,
    ) -> None:
        """Serve the admitted main template and import from one captured readset."""
        template = tmp_path / "greeting.j2"
        dependency = tmp_path / "included.j2"
        template.write_text('{% include "included.j2" %}', encoding="utf-8")
        dependency.write_text("port={{ server.port }}\n", encoding="utf-8")
        captured = u.Cli.template_capture_sources((template,))
        tm.ok(captured)
        template.write_text("replacement\n", encoding="utf-8")
        dependency.write_text("changed\n", encoding="utf-8")
        context = m.Tests.TemplateServerContext(server=m.Tests.TemplateServer(port=42))
        tm.that(u.Cli.template_render(template, context).unwrap(), eq="replacement\n")

        rendered = u.Cli.template_render_authenticated(
            template, context, source_states=captured.value
        )

        tm.ok(rendered)
        tm.that(rendered.value.rendered, eq="port=42\n")
        tm.that(u.Cli.template_render(template, context).unwrap(), eq="replacement\n")

    @staticmethod
    def test_template_markdown_wrap_filter_wraps_to_context_width(
        tmp_path: Path,
    ) -> None:
        """The template owner exposes ``markdown_wrap`` bound to a context width."""
        template = tmp_path / "page.md.j2"
        template.write_text(
            "{% filter markdown_wrap(width) -%}\n"
            "- one two three four five six\n"
            "{% endfilter -%}",
            encoding="utf-8",
        )

        rendered = u.Cli.template_render_authenticated(
            template, m.Tests.TemplateWidthContext(width=16)
        )

        tm.ok(rendered)
        tm.that(rendered.value.rendered, eq="- one two three\n  four five six\n")

    @staticmethod
    @pytest.mark.parametrize(
        "value",
        [
            "owner's/module.py",
            r"^src\\nested\\.*\.py$",
            "line\nbreak",
            "line\rbreak",
            "emoji-\U0001f600/module.py",
            "line\u0085break",
            "line\u2028break",
            "line\u2029break",
            "true",
            "",
        ],
        ids=[
            "apostrophe",
            "backslashes",
            "line-feed",
            "carriage-return",
            "astral-unicode",
            "next-line",
            "line-separator",
            "paragraph-separator",
            "boolean-like-string",
            "empty-string",
        ],
    )
    def test_template_yaml_filter_preserves_values(tmp_path: Path, value: str) -> None:
        """Both render paths serialize mappings without changing scalar values."""
        template = tmp_path / "document.yaml.j2"
        template.write_text("{{ data | toyaml }}", encoding="utf-8")
        context = m.ConfigDocument(
            data={"files": value, "enabled": True, "nested": [value, None, 3]}
        )

        rendered = u.Cli.template_render(template, context)
        authenticated = u.Cli.template_render_authenticated(template, context)

        tm.ok(rendered)
        tm.ok(authenticated)
        for content in (rendered.value, authenticated.value.rendered):
            parsed = u.Cli.yaml_parse(content)
            tm.ok(parsed)
            tm.that(parsed.value, eq=context.data)

    @staticmethod
    def test_captured_template_render_rejects_missing_dependency(
        tmp_path: Path,
    ) -> None:
        """An incomplete readset fails even when the live dependency exists."""
        template = tmp_path / "greeting.j2"
        dependency = tmp_path / "included.j2"
        template.write_text('{% include "included.j2" %}', encoding="utf-8")
        dependency.write_text("live content\n", encoding="utf-8")
        captured = u.Cli.template_capture_sources((template,))
        tm.ok(captured)

        rendered = u.Cli.template_render_authenticated(
            template,
            m.Tests.TemplateEmpty(),
            source_states=tuple(
                state for state in captured.value if state.path == template
            ),
        )

        tm.fail(rendered)
        tm.ok(rendered.exception is not None)

    @staticmethod
    def test_template_render_strict_undefined_fails(tmp_path: Path) -> None:
        """Verify that template render strict undefined fails."""
        tpl = tmp_path / "greeting.j2"
        tpl.write_text("{{ missing_var }}\n", encoding="utf-8")
        result = u.Cli.template_render(tpl, m.Tests.TemplateEmpty())
        tm.fail(result)

    @staticmethod
    def test_template_render_missing_source_fails(tmp_path: Path) -> None:
        """Verify that template render missing source fails."""
        result = u.Cli.template_render(tmp_path / "absent.j2", m.Tests.TemplateEmpty())
        tm.fail(result)
        tm.that((result.error or ""), has=c.Cli.ERR_TEMPLATE_NOT_FOUND)

    @staticmethod
    def test_template_render_to_writes(tmp_path: Path) -> None:
        """Verify that template render to writes."""
        tpl = tmp_path / "t.j2"
        tpl.write_text("value={{ value }}", encoding="utf-8")
        dest = tmp_path / "out" / "rendered.txt"
        result = u.Cli.template_render_dir(
            tmp_path,
            dest.parent,
            m.Tests.TemplateValue(value=42),
            [
                m.Cli.TemplateRenderEntry(
                    relpath_template=Path(tpl.name), output_relpath=Path(dest.name)
                )
            ],
        )
        tm.ok(result)
        tm.that(dest.read_text(encoding="utf-8"), eq="value=42")

    @staticmethod
    def test_config_load_yaml_expands_env(tmp_path: Path) -> None:
        """Verify that config load yaml expands env."""
        source = tmp_path / "app.yaml"
        source.write_text("path: ${CFG_ENGINE_HOME}/data\n", encoding="utf-8")
        with u.Tests.env_vars_context({"CFG_ENGINE_HOME": "/eng"}):
            result = u.Cli.config_load(source)
        tm.ok(result)
        doc = result.unwrap()
        tm.that(doc, is_=m.ConfigDocument)
        tm.that(doc.data["path"], eq="/eng/data")
        tm.that(doc.source_path, eq=str(source))

    @staticmethod
    def test_config_load_json_and_toml(tmp_path: Path) -> None:
        """Verify that config load json and toml."""
        j = tmp_path / "a.json"
        j.write_text('{"k": 1}', encoding="utf-8")
        t_src = tmp_path / "a.toml"
        t_src.write_text("k = 2\n", encoding="utf-8")
        tm.that(u.Cli.config_load(j).unwrap().data["k"], eq=1)
        tm.that(u.Cli.config_load(t_src).unwrap().data["k"], eq=2)

    @staticmethod
    def test_config_load_unsupported_format_fails(tmp_path: Path) -> None:
        """Verify that config load unsupported format fails."""
        bad = tmp_path / "a.ini"
        bad.write_text("k=1", encoding="utf-8")
        result = u.Cli.config_load(bad)
        tm.fail(result)
        tm.that((result.error or ""), has=c.Cli.ERR_CONFIG_UNSUPPORTED_FORMAT)

    @staticmethod
    @pytest.mark.parametrize("read_only", [False, True])
    def test_schema_validate_valid_and_invalid(
        tmp_path: Path, *, read_only: bool
    ) -> None:
        """Verify that schema validate valid and invalid."""
        schema = tmp_path / "s.schema.json"
        schema.write_text(
            '{"type":"object","required":["port"],'
            '"properties":{"port":{"type":"integer"}}}',
            encoding="utf-8",
        )
        valid: t.JsonMapping = {"port": 8080}
        invalid: t.JsonMapping = {"port": "x"}
        if read_only:
            valid = MappingProxyType(valid)
            invalid = MappingProxyType(invalid)
        tm.ok(u.Cli.schema_validate(valid, schema))
        tm.fail(u.Cli.schema_validate(invalid, schema))
        tm.that(valid["port"], eq=8080)
        tm.that(invalid["port"], eq="x")

    @staticmethod
    def test_schema_validate_honours_declared_draft(tmp_path: Path) -> None:
        """A draft-07 schema keeps its ``dependencies`` rule (2020-12 ignores it)."""
        schema = tmp_path / "draft7.schema.json"
        schema.write_text(
            '{"$schema":"http://json-schema.org/draft-07/schema#",'
            '"type":"object","dependencies":{"host":["port"]}}',
            encoding="utf-8",
        )
        tm.ok(u.Cli.schema_validate({"host": "h", "port": 1}, schema))
        tm.fail(u.Cli.schema_validate({"host": "h"}, schema))

    @staticmethod
    def test_config_load_with_schema_pairs(tmp_path: Path) -> None:
        """Verify that config load with schema pairs."""
        source = tmp_path / "app.yaml"
        source.write_text("port: 9000\n", encoding="utf-8")
        schema = tmp_path / "app.schema.json"
        schema.write_text('{"type":"object","required":["port"]}', encoding="utf-8")
        ok = u.Cli.config_load(source, schema_path=schema)
        tm.ok(ok)
        tm.that(ok.unwrap().schema_ref, eq=str(schema))


class TestsFlextCliTemplateRenderDir:
    """Behavior contract for the generic folder engine ``template_render_dir``."""

    @staticmethod
    def test_render_dir_ok_and_strips_suffix(tmp_path: Path) -> None:
        """Verify that render dir ok and strips suffix."""
        root = tmp_path / "tpl"
        (root / "sub").mkdir(parents=True)
        (root / "a.txt.j2").write_text("A={{ value }}\n", encoding="utf-8")
        (root / "sub" / "b.txt.j2").write_text("B={{ value }}\n", encoding="utf-8")
        out = tmp_path / "out"
        entries = (
            m.Cli.TemplateRenderEntry(
                relpath_template=Path("a.txt.j2"),
                output_relpath=Path("a.txt.j2"),
            ),
            m.Cli.TemplateRenderEntry(
                relpath_template=Path("sub/b.txt.j2"),
                output_relpath=Path("sub/b.txt.j2"),
            ),
        )
        result = u.Cli.template_render_dir(
            root,
            out,
            m.Tests.TemplateValue(value=1),
            entries,
        )
        tm.ok(result)
        report = result.unwrap()
        tm.that(report.failed, empty=True)
        tm.that(len(report.created), eq=2)
        tm.that((out / "a.txt").read_text(encoding="utf-8"), eq="A=1\n")
        tm.that((out / "sub" / "b.txt").read_text(encoding="utf-8"), eq="B=1\n")

    @staticmethod
    def test_render_dir_when_false_skips(tmp_path: Path) -> None:
        """Verify that render dir when false skips."""
        root = tmp_path / "tpl"
        root.mkdir()
        (root / "a.j2").write_text("x", encoding="utf-8")
        out = tmp_path / "out"
        entries = (
            m.Cli.TemplateRenderEntry(
                relpath_template=Path("a.j2"),
                output_relpath=Path("a"),
                when=False,
            ),
        )
        report = u.Cli.template_render_dir(
            root,
            out,
            m.Tests.TemplateEmpty(),
            entries,
        ).unwrap()
        tm.that(len(report.skipped), eq=1)
        tm.that(report.created, empty=True)
        tm.fail((out / "a").exists())

    @staticmethod
    def test_render_dir_overwrite_policy(tmp_path: Path) -> None:
        """Verify that render dir overwrite policy."""
        root = tmp_path / "tpl"
        root.mkdir()
        (root / "a.j2").write_text("new={{ value }}", encoding="utf-8")
        out = tmp_path / "out"
        out.mkdir()
        (out / "a").write_text("old", encoding="utf-8")
        skip_entries = (
            m.Cli.TemplateRenderEntry(
                relpath_template=Path("a.j2"),
                output_relpath=Path("a"),
            ),
        )
        skipped = u.Cli.template_render_dir(
            root,
            out,
            m.Tests.TemplateValue(value=1),
            skip_entries,
        ).unwrap()
        tm.that(len(skipped.skipped), eq=1)
        tm.that((out / "a").read_text(encoding="utf-8"), eq="old")
        over_entries = (
            m.Cli.TemplateRenderEntry(
                relpath_template=Path("a.j2"),
                output_relpath=Path("a"),
                overwrite=True,
            ),
        )
        created = u.Cli.template_render_dir(
            root,
            out,
            m.Tests.TemplateValue(value=2),
            over_entries,
        ).unwrap()
        tm.that(len(created.created), eq=1)
        tm.that((out / "a").read_text(encoding="utf-8"), eq="new=2")

    @staticmethod
    def test_render_dir_blocks_escape(tmp_path: Path) -> None:
        """Verify that render dir blocks escape."""
        root = tmp_path / "tpl"
        root.mkdir()
        (root / "a.j2").write_text("x", encoding="utf-8")
        out = tmp_path / "out"
        entries = (
            m.Cli.TemplateRenderEntry(
                relpath_template=Path("a.j2"),
                output_relpath=Path("../escape"),
            ),
        )
        report = u.Cli.template_render_dir(
            root,
            out,
            m.Tests.TemplateEmpty(),
            entries,
        ).unwrap()
        tm.that(report.failed, empty=False)
        tm.that(report.failed[0][1], has=c.Cli.ERR_TEMPLATE_OUTPUT_ESCAPE)
        tm.fail((tmp_path / "escape").exists())

    @staticmethod
    def test_render_dir_missing_root_fails(tmp_path: Path) -> None:
        """Verify that render dir missing root fails."""
        result = u.Cli.template_render_dir(
            tmp_path / "nope",
            tmp_path / "out",
            m.Tests.TemplateEmpty(),
            (),
        )
        tm.fail(result)

    @staticmethod
    def test_render_dir_collects_render_failures(tmp_path: Path) -> None:
        """Verify that render dir collects render failures."""
        root = tmp_path / "tpl"
        root.mkdir()
        (root / "bad.j2").write_text("{{ missing }}\n", encoding="utf-8")
        out = tmp_path / "out"
        entries = (
            m.Cli.TemplateRenderEntry(
                relpath_template=Path("bad.j2"),
                output_relpath=Path("bad"),
            ),
        )
        report = u.Cli.template_render_dir(
            root,
            out,
            m.Tests.TemplateEmpty(),
            entries,
        ).unwrap()
        # NOTE (multi-agent, mro-wkii.17 / agent: make_ssot_audit): assert the
        # public failure payload directly; TemplateRenderReport has no behavior.
        tm.that(report.failed, empty=False)
        tm.that(len(report.failed), eq=1)
