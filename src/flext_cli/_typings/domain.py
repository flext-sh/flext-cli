"""CLI protocol-backed composite aliases.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from inspect import Parameter
from pathlib import Path
from typing import TYPE_CHECKING

from flext_core import p, t
from tomlkit.container import Container, OutOfOrderTableProxy
from tomlkit.items import AoT, Array, Item, Table
from tomlkit.toml_document import TOMLDocument

from flext_cli._constants import FlextCliConstantsEnums
from flext_cli._typings import FlextCliTypesBase

if TYPE_CHECKING:
    from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
    from openpyxl.formatting.formatting import ConditionalFormatting
    from openpyxl.formatting.rule import Rule
    from ruamel.yaml.comments import CommentedMap, CommentedSeq
    from ruamel.yaml.tokens import CommentToken


class FlextCliTypesDomain:
    """Composite CLI aliases built from canonical protocols and core types."""

    type YamlScalar = str | int | float | bool | None
    # mro-pyright-strict: CLI-local YAML tree union. The former ``t.JsonValue``
    # binding pulled pydantic's discriminated ``Annotated`` expansion into every
    # narrowing site, which made ``Unknown`` leak into callers. The recursion
    # stays inside the canonical core containers (``t.JsonList`` /
    # ``t.JsonMapping``); tuples are excluded because ruamel never produces
    # them.
    type YamlCollection = t.JsonList | t.JsonMapping
    type YamlValue = YamlScalar | YamlCollection
    type YamlNode = CommentedMap | CommentedSeq | YamlScalar
    type YamlSequence = CommentedSeq | list[YamlValue]
    type YamlCommentSlot = CommentToken | list[CommentToken] | None
    """One ruamel ``Comment`` slot: a token, a token list, or empty."""
    type XlsxConditionalFormatting = ConditionalFormatting
    """openpyxl conditional-format range entry (registry key)."""
    type XlsxConditionalFormatRule = Rule
    """openpyxl conditional-format rule registered over one range."""
    type DocxParagraphAlignment = WD_PARAGRAPH_ALIGNMENT
    """python-docx paragraph alignment enumeration member."""

    type ResultValue = t.JsonPayload
    type RuleDefinitions = Sequence[t.JsonMapping]
    type RuleMatcher = tuple[
        frozenset[str],
        frozenset[str],
        frozenset[str],
        frozenset[str],
    ]
    type RuleMatchers = Sequence[RuleMatcher]
    type RuleCatalog[TKind] = Mapping[
        TKind,
        Sequence[tuple[frozenset[str], frozenset[str], frozenset[str], frozenset[str]]],
    ]
    type MatchedRuleDefinition[TKind] = tuple[TKind, t.JsonMapping]
    type MatchedRuleDefinitions[TKind] = Sequence[tuple[TKind, t.JsonMapping]]
    type RuleLoadResult[TRuleKind, TFileRuleKind] = tuple[
        Sequence[tuple[TRuleKind, t.JsonMapping]],
        Sequence[tuple[TFileRuleKind, t.JsonMapping]],
    ]
    type RuleLoadOption[TRuleKind, TFileRuleKind] = (
        FlextCliTypesBase.CliValue
        | Path
        | FlextCliTypesDomain.RuleCatalog[TRuleKind]
        | FlextCliTypesDomain.RuleCatalog[TFileRuleKind]
        | None
    )
    type CliParamValue = bool | str
    type CliParamKwargs = Mapping[str, CliParamValue]
    type DefaultAtom = t.Scalar | Sequence[str]
    type ProjectNamesValue = str | Sequence[str]
    type TableHeaders = str | Sequence[str]
    type IntTextValue = int | str
    type MessageType = FlextCliConstantsEnums.MessageTypes
    type CommandParameter = Parameter
    type ModelLike = t.BaseModelType
    type OptionRegistry = Mapping[str, Mapping[str, t.Scalar | Sequence[str]]]
    type NullaryOperation[T] = Callable[[], T]
    type PromptTextReader = Callable[[str], str]
    type CliCommand[TResult: t.JsonPayload = t.JsonPayload] = Callable[..., TResult]
    type DirFdOperation = Callable[..., None]
    # mro-j47u (codex): one generic alias owns formatter data and call contracts.
    type JsonCommandFn = Callable[..., p.Result[t.JsonPayload]]
    type SuccessMessageFormatter[TResult = ResultValue] = Callable[
        [TResult],
        str,
    ]
    type ServiceMessageFormatter = Callable[[str, ResultValue], str]
    type TomlMappingSource = (
        t.JsonPayload
        | t.JsonMapping
        | Mapping[str, t.Scalar]
        | Item
        | TOMLDocument
        | OutOfOrderTableProxy
    )
    type TomlUnwrappedSource = t.JsonPayload | t.JsonMapping | Item
    type TomlStringListSource = (
        TomlUnwrappedSource | Sequence[t.JsonPayload] | Sequence[t.Primitives]
    )
    type TomlRuntimeSource = (
        TOMLDocument
        | Table
        | Item
        | Array
        | AoT
        | Container
        | OutOfOrderTableProxy
        | t.JsonMapping
        | t.JsonPayload
    )
    type TypeKind = FlextCliConstantsEnums.TypeKind
    type TypedExtractValue = str | bool | t.JsonMapping
    type TableDataSource = FlextCliTypesBase.TabularData | Sequence[t.JsonMapping]
    type TextPath = str | Path
    type JsonWriteData = t.JsonPayload | t.JsonMapping


__all__: list[str] = ["FlextCliTypesDomain"]
