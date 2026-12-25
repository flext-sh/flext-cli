"""Higher-level CLI structural contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Callable, MutableMapping, Sequence
from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_cli import t
from flext_cli._protocols import FlextCliProtocolsBase

if TYPE_CHECKING:
    from collections.abc import Hashable, Iterable, Iterator
    from pathlib import Path
    from typing import TextIO

    from flext_cli._protocols import FlextCliProtocolsXlsxEngineRules


class FlextCliProtocolsDomain:
    """CLI domain protocols layered on top of base callable contracts."""

    type ResultRouteHandler = Callable[..., FlextCliProtocolsBase.ErasedCommandResult]

    @runtime_checkable
    class JsonValueProcessor(Protocol):
        """Protocol for JSON-compatible value processors."""

        def __call__(self, value: t.JsonValue) -> t.JsonValue:
            """Transform one JSON-compatible value."""
            ...

    @runtime_checkable
    class YamlAnchorNode(Protocol):
        """ruamel.yaml node surface that can carry YAML anchors.

        NOTE (multi-agent): mirrors the minimal ``yaml_set_anchor`` contract of
        ruamel ``CommentedBase``. Consumed through a ``TypeGuard`` + ``hasattr``
        check (not ``isinstance``) so leaf modules never import ruamel classes.
        """

        def yaml_set_anchor(self, value: str | None) -> None:
            """Set or clear the YAML anchor on the node."""
            ...

    @runtime_checkable
    class YamlCommentToken(Protocol):
        """One comment token of a YAML tree."""

        @property
        def value(self) -> str:
            """The comment text with its framing."""
            ...

    @runtime_checkable
    class YamlCommentSurface(Protocol):
        """ruamel.yaml ``Comment`` surface reached through ``CommentedBase.ca``.

        NOTE (multi-agent): mirrors the consumed slice of ruamel ``Comment``
        (comment payload plus the per-key/item comment slot mapping) so leaf
        modules keep fully typed access; consumed through ``cast`` because the
        ruamel property is unannotated and the module already imports ruamel.
        """

        comment: (
            Sequence[
                FlextCliProtocolsDomain.YamlCommentToken
                | list[FlextCliProtocolsDomain.YamlCommentToken]
                | None
            ]
            | None
        )
        items: MutableMapping[
            str,
            Sequence[
                FlextCliProtocolsDomain.YamlCommentToken
                | list[FlextCliProtocolsDomain.YamlCommentToken]
                | None
            ],
        ]

    @runtime_checkable
    class YamlCommentCarrier(Protocol):
        """ruamel.yaml node exposing its comment surface through ``ca``.

        ``ca`` is read-only like ruamel's ``CommentedBase.ca`` property, so a
        ruamel container satisfies this protocol structurally.
        """

        @property
        def ca(self) -> FlextCliProtocolsDomain.YamlCommentSurface:
            """The node's comment surface."""
            ...

    @runtime_checkable
    class YamlBlockStyleSetter(Protocol):
        """ruamel.yaml block-style surface reached through ``CommentedBase.fa``."""

        def set_block_style(self) -> None:
            """Force block-style rendering on the node."""
            ...

    @runtime_checkable
    class YamlFlowStyleCarrier(Protocol):
        """ruamel.yaml node exposing its style surface through ``fa``."""

        fa: FlextCliProtocolsDomain.YamlBlockStyleSetter

    @runtime_checkable
    class YamlCommentKeySetter(Protocol):
        """ruamel.yaml pre/post-key comment insertion surface of ``CommentedMap``."""

        def yaml_set_comment_before_after_key(
            self,
            key: str,
            before: str | None = None,
            indent: int = 0,
            after: str | None = None,
            after_indent: int | None = None,
        ) -> None:
            """Insert one comment before or after one mapping key."""
            ...

    @runtime_checkable
    class YamlRoundtripEngine(Protocol):
        """ruamel.yaml round-trip engine surface consumed by the YAML engine.

        Pins only the load/dump slice the engine consumes, with typed
        signatures; ``ruamel.yaml.YAML`` satisfies it structurally.
        """

        def load(self, stream: TextIO | str) -> t.Cli.YamlNode:
            """Parse one YAML document from a stream or text."""
            ...

        def load_all(self, stream: TextIO | str) -> Iterable[t.Cli.YamlNode]:
            """Parse every document in a YAML stream."""
            ...

        def dump(self, data: t.Cli.YamlNode, stream: TextIO) -> None:
            """Serialize one YAML tree to a text stream."""
            ...

    @runtime_checkable
    class XlsxConditionalFormattingList(Protocol):
        """openpyxl conditional-formatting registry surface of one worksheet.

        NOTE (multi-agent): openpyxl-stubs leaves ``add`` parameters and rule
        lookups ``Incomplete``/unannotated; this pins the consumed contract.
        """

        def add(
            self,
            range_string: str,
            cf_rule: FlextCliProtocolsXlsxEngineRules.XlsxRule,
        ) -> None:
            """Register one conditional-format rule over one cell range."""
            ...

        def __getitem__(
            self,
            key: Hashable,
        ) -> Sequence[FlextCliProtocolsXlsxEngineRules.XlsxRule]:
            """Return the rules attached to one conditional-format entry."""
            ...

        def __iter__(self) -> Iterator[Hashable]:
            """Iterate the registered conditional-format entries."""
            ...

    @runtime_checkable
    class XlsxDataValidationSurface(Protocol):
        """openpyxl data-validation range-attachment surface."""

        def add(self, cell: str) -> None:
            """Attach the validation to one cell range reference."""
            ...

    @runtime_checkable
    class JinjaTemplateRenderer(Protocol):
        """jinja2 template render surface consumed by the template utilities."""

        def render(
            self,
            variables: t.JsonMapping,
        ) -> str:
            """Render the template with one variable mapping."""
            ...

    @runtime_checkable
    class JsonSchemaValidator(Protocol):
        """jsonschema validator surface consumed by config validation."""

        def validate(
            self,
            instance: t.JsonMapping,
        ) -> None:
            """Validate one instance; raise on the first violation."""
            ...

    @runtime_checkable
    class XlsxFontStyleSurface(Protocol):
        """openpyxl font style surface consumed by the style readers.

        NOTE (multi-agent): openpyxl-stubs types these members as unparameterized
        ``Alias`` descriptors (Unknown); the surface pins the real runtime value
        types of the aliased ``sz``/``b``/``i``/``u`` descriptors.
        """

        size: float | None
        bold: bool | None
        italic: bool | None
        underline: t.Cli.XlsxUnderlineStyle | None

    @runtime_checkable
    class XlsxProtectionSurface(Protocol):
        """openpyxl cell-protection surface consumed by snapshot values."""

        locked: bool
        hidden: bool

    @runtime_checkable
    class XlsxRowDimensionSurface(Protocol):
        """openpyxl row-dimension surface consumed by snapshot structure."""

        height: float | None

    @runtime_checkable
    class DocxParagraphFormatSurface(Protocol):
        """python-docx paragraph-format surface consumed by readers and tests.

        NOTE (multi-agent): python-docx annotates these properties without
        return types (Unknown); the surface pins their real runtime value types
        (alignment member or tri-state flag, ``None`` when inherited).
        """

        alignment: int | None
        keep_together: bool | None
        keep_with_next: bool | None
        page_break_before: bool | None
        widow_control: bool | None

    @runtime_checkable
    class ModelCommandHandler[TParams: t.Cli.ModelLike, TResult: t.JsonPayload](
        Protocol
    ):
        """Protocol for model-driven CLI command execution."""

        def __call__(self, params: TParams, /) -> TResult:
            """Execute one model-backed CLI command and return its value unchanged."""
            ...

    @runtime_checkable
    class CommandEntry(Protocol):
        """Protocol for command registry entries."""

        name: str
        # mro-j47u (codex): callable behavior remains in the p facade.
        handler: FlextCliProtocolsBase.CliCommandWrapper

    @runtime_checkable
    class DeclarativeRuleType[TRule](Protocol):
        """Class contract for one settings-backed declarative rule implementation."""

        RULE_MATCHERS: t.Cli.RuleMatchers

        def __call__(self, settings: t.JsonMapping, /) -> TRule:
            """Instantiate one runtime rule from one validated rule definition."""
            ...

    @runtime_checkable
    class DeclarativeFileRuleType[TRule](Protocol):
        """Class contract for one no-arg declarative file-rule implementation."""

        RULE_MATCHERS: t.Cli.RuleMatchers

        def __call__(self) -> TRule:
            """Instantiate one file rule without extra runtime settings."""
            ...

    @runtime_checkable
    class SummaryStats(Protocol):
        """Workspace orchestration summary payload contract."""

        @property
        def verb(self) -> str:
            """Verb label for the summary block."""
            ...

        @property
        def total(self) -> int:
            """Total processed items."""
            ...

        @property
        def success(self) -> int:
            """Successful items."""
            ...

        @property
        def failed(self) -> int:
            """Failed items."""
            ...

        @property
        def skipped(self) -> int:
            """Skipped items."""
            ...

        @property
        def elapsed(self) -> float:
            """Elapsed time in seconds."""
            ...

    @runtime_checkable
    class ProjectFailureInfo(Protocol):
        """Per-project failure descriptor for verbose diagnostics."""

        @property
        def project(self) -> str:
            """Project name."""
            ...

        @property
        def elapsed(self) -> float:
            """Elapsed time in seconds."""
            ...

        @property
        def error_count(self) -> int:
            """Total project errors."""
            ...

        @property
        def log_path(self) -> Path:
            """Path to the project log."""
            ...

        @property
        def max_show(self) -> int:
            """Maximum errors to render."""
            ...

        @property
        def errors(self) -> Sequence[str]:
            """Rendered error excerpt lines."""
            ...


__all__: list[str] = ["FlextCliProtocolsDomain"]
