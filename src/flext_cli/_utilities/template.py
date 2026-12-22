"""Generic Jinja2 template helpers shared through ``u.Cli.template_render``.

flext-cli owns the universal template engine (ADR-005). Any FLEXT project or the
``~/.ai-hub`` control plane renders ``templates/*.j2`` through here instead of
importing Jinja2 directly or inlining template bodies in Python strings.

The ``toyaml`` filter uses the existing YAML writer. Serialize complete mappings
with ``allow_unicode=False`` before applying Jinja's ``indent`` filter so Unicode
line separators retain their native YAML escapes.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Callable, MutableMapping, MutableSequence
from pathlib import Path
from typing import TYPE_CHECKING, cast, override

from flext_core import u
from jinja2 import BaseLoader, Environment, StrictUndefined, meta
from jinja2.exceptions import TemplateError, TemplateNotFound
from jinja2.loaders import FileSystemLoader
from jinja2.sandbox import SandboxedEnvironment
from jinja2.utils import select_autoescape

import flext_cli
from flext_cli import _utilities, p
from flext_cli._utilities import _files

if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import ClassVar

    from flext_cli import t


class FlextCliUtilitiesTemplate:
    """Generic Jinja2 render helpers (ADR-005 template SSOT)."""

    class _ContentLoader(FileSystemLoader):
        """Keep compiled templates only while their source content is unchanged."""

        @override
        def get_source(
            self,
            environment: Environment,
            template: str,
        ) -> tuple[str, str, Callable[[], bool]]:
            content, filename, _ = super().get_source(environment, template)
            # Timestamp precision (or preserved mtimes) cannot prove freshness.
            return (
                content,
                filename,
                lambda: Path(filename).read_text(encoding=self.encoding) == content,
            )

    class _AuthenticatedLoader(BaseLoader):
        """Load every Jinja source once from descriptor-authenticated bytes."""

        def __init__(
            self,
            search_path: Path,
            source_states: Sequence[p.Cli.AtomicFileState] | None = None,
        ) -> None:
            self.search_path = search_path
            self.source_states: MutableMapping[Path, p.Cli.AtomicFileState] = {
                state.path: state for state in source_states or ()
            }
            self.captured = source_states is not None
            self.failure: str | None = None

        @override
        def get_source(
            self,
            environment: Environment,
            template: str,
        ) -> tuple[str, str, None]:
            """Return immutable captured text for one root-contained template.

            Returns:
                Immutable captured text for one root-contained template.

            Raises:
                TemplateNotFound: If ``relative.is_absolute() or '..' in relative.parts
                    or (not source.is_relative_to(self.search_path))``; or if
                    ``existing.content is None``; or if ``snapshot.failure``; or if a
                    ``UnicodeDecodeError`` is caught.

            """
            del environment
            relative = Path(template)
            source = (self.search_path / relative).absolute()
            if (
                relative.is_absolute()
                or ".." in relative.parts
                or not source.is_relative_to(self.search_path)
            ):
                self.failure = f"template source escapes its root: {template}"
                raise TemplateNotFound(template)
            existing = self.source_states.get(source)
            if existing is None:
                if self.captured:
                    self.failure = (
                        f"template source is outside captured inputs: {source}"
                    )
                    raise TemplateNotFound(template)
                snapshot = (
                    _files.FlextCliUtilitiesFilesBinaryReads
                ).atomic_read_binary_file_state(
                    source,
                    required=True,
                )
                if snapshot.failure:
                    self.failure = (
                        snapshot.error or f"template snapshot failed: {source}"
                    )
                    raise TemplateNotFound(template)
                existing = snapshot.value
                self.source_states[source] = existing
            if existing.content is None:
                self.failure = f"authenticated template has no bytes: {source}"
                raise TemplateNotFound(template)
            try:
                content = existing.content.decode(flext_cli.c.DEFAULT_ENCODING)
            except UnicodeDecodeError as exc:
                self.failure = f"decode authenticated template {source}: {exc}"
                raise TemplateNotFound(template) from exc
            return content, str(source), None

        def capture_references(self, environment: Environment, template: str) -> None:
            """Capture a root's static references through this authenticated loader.

            The pending stack retains native discovery and LIFO traversal order.
            Existing states terminate cycles without reopening authenticated files.

            Raises:
                ValueError: If a template reference is not statically declared.

            """
            pending = [template]
            while pending:
                name = pending.pop()
                if self.search_path / name in self.source_states:
                    continue
                content, _, _ = self.get_source(environment, name)
                for dependency in meta.find_referenced_templates(
                    environment.parse(content),
                ):
                    if dependency is None:
                        msg = f"template input is not statically declared: {name}"
                        raise ValueError(msg)
                    pending.append(dependency)

    # NOTE (multi-agent, mro-wkii.17 / agent: make_ssot_audit): template
    # contexts retain their validated model identity until the Jinja egress.
    # Why: Jinja caches compiled template bytecode on the environment, so a
    # fresh environment per render recompiles every template source. One
    # environment per search directory keeps that cache alive for the process
    # while auto_reload still serves edited sources.
    _environments: ClassVar[t.Cli.TemplateEnvironmentCache] = {}

    @staticmethod
    def _install_filters(environment: Environment) -> None:
        """Bind both renderers to the same canonical domain writers."""
        environment.filters[flext_cli.c.Cli.TEMPLATE_FILTER_MARKDOWN_WRAP] = (
            _utilities.FlextCliUtilitiesMarkdown.markdown_wrap
        )
        environment.filters[flext_cli.c.Cli.TEMPLATE_FILTER_YAML] = (
            _utilities.FlextCliUtilitiesYaml.yaml_dump_str
        )

    @classmethod
    def template_environment(cls, search_path: Path) -> SandboxedEnvironment:
        """Return the process-wide strict, sandboxed engine for a directory.

        Returns:
            The process-wide strict, sandboxed engine for a directory.

        """
        key = str(search_path.resolve())
        cached = cls._environments.get(key)
        if cached is not None:
            return cached
        environment = SandboxedEnvironment(
            loader=cls._ContentLoader(key),
            undefined=StrictUndefined,
            trim_blocks=flext_cli.c.Cli.TEMPLATE_TRIM_BLOCKS,
            lstrip_blocks=flext_cli.c.Cli.TEMPLATE_LSTRIP_BLOCKS,
            keep_trailing_newline=flext_cli.c.Cli.TEMPLATE_KEEP_TRAILING_NEWLINE,
            autoescape=select_autoescape(),
            auto_reload=True,
        )
        cls._install_filters(environment)
        cls._environments[key] = environment
        return environment

    @staticmethod
    def template_render(path: Path, context: p.BaseModel) -> p.Result[str]:
        """Render a ``templates/*.j2`` file with ``context`` → ``r[str]``.

        Fail-closed: a missing template or any Jinja error (including undefined
        variables via ``StrictUndefined``) is a failed ``r[T]``.

        Returns:
            The resulting ``p.Result[str]``.

        """
        if not path.is_file():
            return flext_cli.r[str].fail(
                f"{flext_cli.c.Cli.ERR_TEMPLATE_NOT_FOUND}: {path}"
            )
        env = FlextCliUtilitiesTemplate.template_environment(path.parent)
        template = cast("p.Cli.JinjaTemplateRenderer", env.get_template(path.name))
        return u.try_(
            lambda: template.render(context.model_dump(mode="json")),
            catch=(TemplateError, OSError),
            op_name="template_render",
        )

    @staticmethod
    def template_capture_sources(
        paths: Sequence[Path],
    ) -> p.Result[tuple[p.Cli.AtomicFileState, ...]]:
        """Capture declared Jinja imports through the existing native loader.

        Each root retains an independent authenticated dependency traversal;
        source states are merged in caller order without copying their contents.

        Returns:
            Every descriptor-authenticated input of the declared templates.

        """

        def capture() -> tuple[p.Cli.AtomicFileState, ...]:
            states: MutableMapping[Path, p.Cli.AtomicFileState] = {}
            for path in paths:
                source = path.expanduser().absolute()
                loader = FlextCliUtilitiesTemplate._AuthenticatedLoader(source.parent)
                environment = FlextCliUtilitiesTemplate.template_environment(
                    source.parent,
                )
                loader.capture_references(environment, source.name)
                states.update(loader.source_states)
            return tuple(states.values())

        return u.try_(
            capture,
            catch=(TemplateError, OSError, ValueError),
            op_name="template_capture_sources",
        )

    @staticmethod
    def template_render_authenticated(
        path: Path,
        context: p.BaseModel,
        *,
        source_states: Sequence[p.Cli.AtomicFileState] | None = None,
    ) -> p.Result[p.Cli.AuthenticatedTemplateRender]:
        """Render only descriptor-authenticated bytes and return all source states.

        Returns:
            The resulting ``p.Result[p.Cli.AuthenticatedTemplateRender]``.

        """
        source = path.expanduser().absolute()
        loader = FlextCliUtilitiesTemplate._AuthenticatedLoader(
            source.parent,
            source_states,
        )
        environment = SandboxedEnvironment(
            loader=loader,
            undefined=StrictUndefined,
            trim_blocks=flext_cli.c.Cli.TEMPLATE_TRIM_BLOCKS,
            lstrip_blocks=flext_cli.c.Cli.TEMPLATE_LSTRIP_BLOCKS,
            keep_trailing_newline=flext_cli.c.Cli.TEMPLATE_KEEP_TRAILING_NEWLINE,
            autoescape=select_autoescape(),
            auto_reload=False,
        )
        FlextCliUtilitiesTemplate._install_filters(environment)
        rendered = u.try_(
            lambda: cast(
                "p.Cli.JinjaTemplateRenderer",
                environment.get_template(source.name),
            ).render(context.model_dump(mode="json")),
            catch=(TemplateError, OSError),
            op_name="template_render_authenticated",
        )
        if rendered.failure:
            return flext_cli.r[p.Cli.AuthenticatedTemplateRender].fail(
                loader.failure
                or rendered.error
                or f"{flext_cli.c.Cli.ERR_TEMPLATE_RENDER_FAILED}: {source}",
                exception=rendered.exception,
                error_code=rendered.error_code,
                error_data=rendered.error_data,
            )
        return flext_cli.r[p.Cli.AuthenticatedTemplateRender].ok(
            flext_cli.m.Cli.AuthenticatedTemplateRender(
                rendered=rendered.value,
                source_states=tuple(
                    flext_cli.m.Cli.AtomicFileState.model_validate(state)
                    for state in loader.source_states.values()
                ),
            ),
        )

    @staticmethod
    def _template_render_to(
        path: Path, dest: Path, context: p.BaseModel
    ) -> p.Result[bool]:
        """Render ``path`` with ``context`` and write it to ``dest`` → ``r[bool]``.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        rendered = FlextCliUtilitiesTemplate.template_render(path, context)
        if rendered.failure:
            return flext_cli.r[bool].from_failure(rendered)
        return u.try_(
            lambda: FlextCliUtilitiesTemplate._write(dest, rendered.value),
            catch=OSError,
            op_name="template_render_to",
        )

    @staticmethod
    def template_render_dir(
        templates_root: Path,
        output_root: Path,
        context: p.BaseModel,
        entries: Sequence[p.Cli.TemplateRenderEntry],
        *,
        options: p.Cli.TemplateRenderOptions | None = None,
    ) -> p.Result[p.Cli.TemplateRenderReport]:
        """Render every entry from ``templates_root`` into ``output_root``.

        Generic, folder-parameterized engine (ADR-005): the caller supplies the
        templates folder, an ordered list of entries (data), and a context; the
        engine mirrors the tree, strips the template suffix, and reports
        created/skipped/failed per entry. It carries no FLEXT naming policy —
        output paths and context are fully resolved by the caller.

        Optional ``options`` groups the suffix and overwrite policy; omitting
        it retains the canonical suffix and preserves existing destinations.

        Fail-closed on a missing templates root. Per-entry render failures and
        path-escape attempts are accumulated in ``TemplateRenderReport.failed``;
        the caller decides the fail policy (the report is always returned).

        Returns:
            The resulting ``p.Result[p.Cli.TemplateRenderReport]``.

        """
        if not templates_root.is_dir():
            return flext_cli.r[p.Cli.TemplateRenderReport].fail(
                f"{flext_cli.c.Cli.ERR_TEMPLATE_NOT_FOUND}: {templates_root}",
            )
        render_options = options or flext_cli.m.Cli.TemplateRenderOptions()
        root = output_root.resolve()
        created: list[Path] = []
        skipped: list[Path] = []
        failed: list[tuple[Path, str]] = []
        for entry in entries:
            dest = FlextCliUtilitiesTemplate._entry_destination(
                entry, output_root, render_options.strip_suffix
            )
            escape = FlextCliUtilitiesTemplate._destination_escape(dest, root)
            if escape is not None:
                failed.append((dest, escape))
            elif not entry.when or (
                dest.exists() and not (entry.overwrite or render_options.overwrite)
            ):
                skipped.append(dest)
            else:
                result = FlextCliUtilitiesTemplate._template_render_to(
                    templates_root / entry.relpath_template, dest, context
                )
                if result.failure:
                    failed.append((
                        dest,
                        result.error or flext_cli.c.Cli.ERR_TEMPLATE_RENDER_FAILED,
                    ))
                else:
                    created.append(dest)
        report = flext_cli.m.Cli.TemplateRenderReport(
            created=tuple(created),
            skipped=tuple(skipped),
            failed=tuple(failed),
        )
        return flext_cli.r[p.Cli.TemplateRenderReport].ok(report)

    @staticmethod
    def _entry_destination(
        entry: p.Cli.TemplateRenderEntry,
        output_root: Path,
        strip_suffix: str,
    ) -> Path:
        """Return one entry's destination with the template suffix stripped.

        Returns:
            The destination path under ``output_root``.

        """
        out_rel = entry.output_relpath
        if strip_suffix and str(out_rel).endswith(strip_suffix):
            out_rel = Path(str(out_rel)[: -len(strip_suffix)])
        return output_root / out_rel

    @staticmethod
    def _destination_escape(dest: Path, root: Path) -> str | None:
        """Report whether one destination resolves outside the output root.

        Returns:
            The escape diagnostic, or ``None`` for a contained destination.

        """
        try:
            contained = dest.resolve().is_relative_to(root)
        except (OSError, ValueError) as exc:
            return (
                flext_cli
                .r[str]
                .fail(flext_cli.c.Cli.ERR_TEMPLATE_OUTPUT_ESCAPE, exception=exc)
                .error
                or flext_cli.c.Cli.ERR_TEMPLATE_OUTPUT_ESCAPE
            )
        return None if contained else flext_cli.c.Cli.ERR_TEMPLATE_OUTPUT_ESCAPE

    @staticmethod
    def _write(dest: Path, content: str) -> bool:
        """Write ``content`` to ``dest``, creating parents; return ``True``.

        Returns:
            The resulting ``bool``.

        """
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding=flext_cli.c.DEFAULT_ENCODING)
        return True


__all__: MutableSequence[str] = ["FlextCliUtilitiesTemplate"]
