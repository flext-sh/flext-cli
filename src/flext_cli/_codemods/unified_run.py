"""Rewire every caller of the retired command variants onto ``u.Cli.run``.

``u.Cli.run`` is the one host-process verb; the former variants are now its
parameters. This codemod rewrites each call in place, preserving formatting,
and refuses nothing silently: every reference it cannot rewrite with
certainty is reported with its location, and the run exits non-zero, so a
migration is only complete when the report is empty.

Usage, from a consumer checkout after upgrading flext-cli::

    python -m flext_cli._codemods.unified_run src tests        # rewrite
    python -m flext_cli._codemods.unified_run --check src tests  # report only

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import re
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import ClassVar, override

import libcst as cst
from libcst.metadata import (
    CodeRange,
    MetadataWrapper,
    PositionProvider,
    QualifiedNameProvider,
)


class _Rewire(cst.CSTTransformer):
    """Rewrite retired variant calls; record what cannot be rewritten."""

    METADATA_DEPENDENCIES = (PositionProvider, QualifiedNameProvider)

    # Variant -> keyword arguments it becomes on ``run``.
    VARIANTS: ClassVar[dict[str, tuple[tuple[str, str], ...]]] = {
        "run_raw": (("check", "False"),),
        "run_checked": (("returns", '"ok"'),),
        "run_live": (("capture", "False"),),
        "run_bytes": (("check", "False"), ("returns", '"bytes"')),
        "run_to_file": (("check", "False"),),
        "process_start": (("returns", '"process"'),),
        "capture": (("returns", '"stdout"'),),
    }
    # ``env``/``remove_env_keys`` were duplicate shortcuts of ProcessOptions;
    # folding them needs the caller's options object, so they are reported.
    _UNFOLDABLE: ClassVar[frozenset[str]] = frozenset({"env", "remove_env_keys"})
    # run_to_file(cmd, output_file, cwd, timeout): the spool target's slot.
    _SPOOL_POSITION: ClassVar[int] = 1

    def __init__(self, path: Path, *, has_m: bool) -> None:
        super().__init__()
        self.path = path
        # Folding env shortcuts names ``m.Cli.ProcessOptions``; only modules
        # that already bind the FLEXT model facade ``m`` can take it.
        self.has_m = has_m
        self.needs_m = False
        self.rewritten = 0
        self.unrecognized: list[str] = []
        # The callee node of every call; an owned attribute outside this set
        # is a bare reference that has no call to rewrite.
        self._callees: set[int] = set()

    # The FLEXT facade alias is ``u`` in every project and in this one; a
    # project re-exports it through its own ``tests``/package name, so the
    # resolved tail is what identifies the class, not the module prefix.
    _FACADE_TAIL: ClassVar[str] = ".u.Cli"

    def _owns(self, receiver: cst.BaseExpression) -> bool:
        # Resolve aliases and reject local shadowing before changing a call: a
        # local ``u`` has no qualified name at all, so it is never rewritten.
        names = self.get_metadata(QualifiedNameProvider, receiver, set())
        return bool(names) and all(
            name.name.endswith(self._FACADE_TAIL) for name in names
        )

    def _where(self, node: cst.CSTNode) -> str:
        position = self.get_metadata(PositionProvider, node)
        if not isinstance(position, CodeRange):
            return str(self.path)
        return f"{self.path}:{position.start.line}"

    @override
    def leave_Attribute(
        self,
        original_node: cst.Attribute,
        updated_node: cst.Attribute,
    ) -> cst.Attribute:
        # A bare reference (passed as a callable, patched, aliased) has no
        # call to rewrite; it is reported, never guessed.
        name = original_node.attr.value
        if name in self.VARIANTS and id(original_node) not in self._callees:
            receiver = cst.Module([]).code_for_node(original_node.value)
            if self._owns(original_node.value):
                self.unrecognized.append(
                    f"{self._where(original_node)}: bare reference to "
                    f"{receiver}.{name}",
                )
        return updated_node

    @override
    def visit_SimpleString(self, node: cst.SimpleString) -> None:
        # Source handed to a child interpreter lives in a string, where no
        # syntax tree reaches it; it is reported so nobody ships it broken.
        retired = [
            name
            for name in self.VARIANTS
            if name != "capture" and f".{name}(" in node.value
        ]
        if retired or ".Cli.capture(" in node.value:
            self.unrecognized.append(
                f"{self._where(node)}: retired variant inside a string literal",
            )

    @override
    def visit_Import(self, node: cst.Import) -> bool:
        # Module paths named like a variant (``_runtime.process_start``) are
        # modules, not the retired methods.
        return False

    @override
    def visit_ImportFrom(self, node: cst.ImportFrom) -> bool:
        return False

    @override
    def visit_Call(self, node: cst.Call) -> None:
        self._callees.add(id(node.func))

    @override
    def leave_Call(
        self,
        original_node: cst.Call,
        updated_node: cst.Call,
    ) -> cst.BaseExpression:
        func = updated_node.func
        if not isinstance(func, cst.Attribute):
            return updated_node
        name = func.attr.value
        if name not in self.VARIANTS:
            return updated_node
        original_func = original_node.func
        if not isinstance(original_func, cst.Attribute) or not self._owns(
            original_func.value
        ):
            if isinstance(func.value, cst.Attribute) and func.value.attr.value == "Cli":
                self.unrecognized.append(
                    f"{self._where(original_node)}: unverified owner of {name}",
                )
            return updated_node
        keywords = {
            arg.keyword.value for arg in updated_node.args if arg.keyword is not None
        }
        args: list[cst.Arg] | None = list(updated_node.args)
        if not self._owns(func.value):
            # An instance attribute typed as CommandRunner (self._runner) is
            # the same class under a different name; report it instead of
            # silently leaving the call untouched.
            if isinstance(func.value, cst.Attribute) and func.value.attr.value in {
                "runner",
                "_runner",
                "u",
            }:
                self.unrecognized.append(
                    f"{self._where(original_node)}: unverified owner of {name}",
                )
            return updated_node
        if args is not None and keywords & self._UNFOLDABLE:
            args = self._fold_environment(args, keywords)
        if args is not None and name == "run_to_file":
            args = self._spool_keyword(args, keywords)
        if args is None:
            self.unrecognized.append(
                f"{self._where(original_node)}: {name} needs a hand rewrite "
                "(env shortcuts beside options=, or no output_file)",
            )
            return updated_node
        args.extend(
            self._keyword(keyword, cst.parse_expression(value))
            for keyword, value in self.VARIANTS[name]
            if keyword not in keywords
        )
        args = self._comma_separate(args)
        self.rewritten += 1
        return updated_node.with_changes(
            func=func.with_changes(attr=cst.Name("run")),
            args=args,
        )

    @staticmethod
    def _keyword(name: str, value: cst.BaseExpression) -> cst.Arg:
        """Build one ``name=value`` argument in the project's spacing.

        Returns:
            The keyword argument.

        """
        return cst.Arg(
            keyword=cst.Name(name),
            value=value,
            equal=cst.AssignEqual(
                whitespace_before=cst.SimpleWhitespace(""),
                whitespace_after=cst.SimpleWhitespace(""),
            ),
        )

    def _fold_environment(
        self,
        args: list[cst.Arg],
        keywords: set[str],
    ) -> list[cst.Arg] | None:
        """Fold the duplicate env shortcuts into the ProcessOptions they mirror.

        Returns:
            The rewritten arguments, or ``None`` when an ``options=`` already
            exists and the merge is the caller's decision.

        """
        if "options" in keywords or any(arg.star for arg in args):
            return None
        folded = [
            arg
            for arg in args
            if arg.keyword is not None and arg.keyword.value in self._UNFOLDABLE
        ]
        first = args.index(folded[0])
        end = first + len(folded)
        if args[first:end] != folded:
            return None
        self.needs_m = self.needs_m or not self.has_m
        fields = ", ".join(
            f"{arg.keyword.value}={cst.Module([]).code_for_node(arg.value)}"
            for arg in folded
            if arg.keyword is not None
        )
        return [
            *args[:first],
            self._keyword(
                "options",
                cst.parse_expression(f"m.Cli.ProcessOptions({fields})"),
            ),
            *args[end:],
        ]

    def _spool_keyword(
        self,
        args: list[cst.Arg],
        keywords: set[str],
    ) -> list[cst.Arg] | None:
        """Move run_to_file's positional spool target to ``output_file=``.

        Returns:
            The rewritten arguments, or ``None`` when no spool target exists.

        """
        if "output_file" in keywords:
            return args
        positional = [arg for arg in args if arg.keyword is None]
        names = ("output_file", "cwd", "timeout")
        if (
            len(positional) <= self._SPOOL_POSITION
            or len(positional) > self._SPOOL_POSITION + len(names)
            or any(arg.star for arg in args)
        ):
            return None
        # Keep path, cwd and timeout expressions in their evaluation order.
        for index, name in enumerate(names, start=self._SPOOL_POSITION):
            if index < len(positional):
                args[index] = self._keyword(name, args[index].value)
        return args

    @staticmethod
    def _comma_separate(args: Sequence[cst.Arg]) -> list[cst.Arg]:
        """Give every argument but the last a comma, keeping existing ones.

        Returns:
            The arguments with their separating commas.

        """
        separated: list[cst.Arg] = []
        for index, arg in enumerate(args):
            needs_comma = index < len(args) - 1 and isinstance(
                arg.comma, cst.MaybeSentinel
            )
            separated.append(
                arg.with_changes(
                    comma=cst.Comma(whitespace_after=cst.SimpleWhitespace(" ")),
                )
                if needs_comma
                else arg,
            )
        return separated


class _BindModels(cst.CSTTransformer):
    """Add ``m`` to the import that already binds the project's ``u`` facade."""

    def __init__(self) -> None:
        super().__init__()
        self.bound = False

    @override
    def leave_ImportFrom(
        self,
        original_node: cst.ImportFrom,
        updated_node: cst.ImportFrom,
    ) -> cst.ImportFrom:
        names = updated_node.names
        if self.bound or isinstance(names, cst.ImportStar):
            return updated_node
        if not any(alias.name.value == "u" for alias in names):
            return updated_node
        self.bound = True
        aliases = [*names, cst.ImportAlias(name=cst.Name("m"))]
        aliases.sort(key=lambda alias: cst.Module([]).code_for_node(alias.name))
        return updated_node.with_changes(
            names=[
                alias.with_changes(
                    comma=cst.Comma(whitespace_after=cst.SimpleWhitespace(" "))
                    if index < len(aliases) - 1
                    else cst.MaybeSentinel.DEFAULT,
                )
                for index, alias in enumerate(aliases)
            ],
        )


def _python_files(roots: Sequence[str]) -> list[Path]:
    files: list[Path] = []
    for root in roots:
        path = Path(root)
        files.extend([path] if path.is_file() else sorted(path.rglob("*.py")))
    # The migrations name the retired variants on purpose; they are not callers.
    return [
        file
        for file in files
        if "__pycache__" not in file.parts and "_codemods" not in file.parts
    ]


def main(argv: Sequence[str]) -> int:
    """Rewrite (or, with ``--check``, report) every retired variant call.

    Returns:
        0 when nothing is left to migrate by hand, 1 otherwise.

    """
    check_only = "--check" in argv
    roots = [arg for arg in argv if arg != "--check"] or ["."]
    rewritten = 0
    unrecognized: list[str] = []
    changes: dict[Path, str] = {}
    for file in _python_files(roots):
        source = file.read_text(encoding="utf-8")
        if not any(f".{name}" in source for name in _Rewire.VARIANTS):
            continue
        rewire = _Rewire(
            file,
            has_m=re.search(r"^from \S+ import .*\bm\b", source, re.MULTILINE)
            is not None,
        )
        module = MetadataWrapper(cst.parse_module(source)).visit(rewire)
        if rewire.needs_m:
            binder = _BindModels()
            module = module.visit(binder)
            if not binder.bound:
                rewire.unrecognized.append(
                    f"{file}: folded env options need ``m`` but no import binds ``u``",
                )
        rewritten += rewire.rewritten
        unrecognized.extend(rewire.unrecognized)
        if rewire.rewritten:
            changes[file] = module.code
    if not check_only:
        for file, source in changes.items():
            file.write_text(source, encoding="utf-8")
    verb = "would rewrite" if check_only or unrecognized else "rewrote"
    sys.stdout.write(f"{verb} {rewritten} call(s)\n")
    for entry in unrecognized:
        sys.stdout.write(f"UNRECOGNIZED {entry}\n")
    pending = rewritten if check_only else 0
    return 1 if unrecognized or pending else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
