"""Behavioral tests for the public ``u.Cli`` conversion contract.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import pytest

import tests
from tests import c, t


class TestsFlextCliConversion:
    """Behavioral contract of ``u.Cli`` conversion helpers."""

    @staticmethod
    @pytest.mark.parametrize(
        ("kind", "default", "expected"),
        c.Tests.CONVERSION_STR_CASES,
    )
    def test_default_for_type_kind_str(
        kind: t.Cli.TypeKind,
        default: t.JsonValue | None,
        expected: t.JsonValue,
    ) -> None:
        """Verify that default for type kind str."""
        result = tests.u.Cli.default_for_type_kind(kind, default)
        tests.tm.that(result, eq=expected)

    @staticmethod
    @pytest.mark.parametrize(
        ("kind", "default", "expected"),
        c.Tests.CONVERSION_BOOL_CASES,
    )
    def test_default_for_type_kind_bool(
        kind: t.Cli.TypeKind,
        default: t.JsonValue | None,
        expected: t.JsonValue,
    ) -> None:
        """Verify that default for type kind bool."""
        result = tests.u.Cli.default_for_type_kind(kind, default)
        tests.tm.that(result, eq=expected)

    @staticmethod
    @pytest.mark.parametrize(
        ("kind", "default", "expected"),
        c.Tests.CONVERSION_DICT_CASES,
    )
    def test_default_for_type_kind_dict(
        kind: t.Cli.TypeKind,
        default: t.JsonValue | None,
        expected: t.JsonValue,
    ) -> None:
        """Verify that default for type kind dict."""
        result = tests.u.Cli.default_for_type_kind(kind, default)
        tests.tm.that(result, eq=expected)

    @staticmethod
    def test_resolve_optional_path_with_path(tmp_path: Path) -> None:
        """Verify that resolve optional path with path."""
        result = tests.u.Cli.resolve_optional_path(tmp_path, default=Path("/fallback"))
        tests.tm.that(result, eq=tmp_path)

    @staticmethod
    def test_resolve_optional_path_with_str(tmp_path: Path) -> None:
        """Verify that resolve optional path with str."""
        result = tests.u.Cli.resolve_optional_path(
            str(tmp_path), default=Path("/fallback")
        )
        tests.tm.that(result, eq=tmp_path)

    @staticmethod
    def test_resolve_optional_path_with_empty_str(tmp_path: Path) -> None:
        """Verify that resolve optional path with empty str."""
        result = tests.u.Cli.resolve_optional_path("  ", default=tmp_path)
        tests.tm.that(result, eq=tmp_path)

    @staticmethod
    def test_resolve_optional_path_with_none(tmp_path: Path) -> None:
        """Verify that resolve optional path with none."""
        result = tests.u.Cli.resolve_optional_path(None, default=tmp_path)
        tests.tm.that(result, eq=tmp_path)

    @staticmethod
    def test_normalize_optional_text_path(tmp_path: Path) -> None:
        """Verify that normalize optional text path."""
        result = tests.u.Cli.normalize_required_text(tmp_path, default="fallback")
        tests.tm.that(result, eq=str(tmp_path))

    @staticmethod
    def test_normalize_optional_text_str() -> None:
        """Verify that normalize optional text str."""
        result = tests.u.Cli.normalize_required_text("  hello  ", default="fallback")
        tests.tm.that(result, eq="hello")

    @staticmethod
    def test_normalize_optional_text_empty_str() -> None:
        """Verify that normalize optional text empty str."""
        result = tests.u.Cli.normalize_required_text("   ", default="fallback")
        tests.tm.that(result, eq="fallback")

    @staticmethod
    def test_normalize_optional_text_none() -> None:
        """Verify that normalize optional text none."""
        result = tests.u.Cli.normalize_required_text(None, default="fallback")
        tests.tm.that(result, eq="fallback")

    @staticmethod
    def test_normalize_optional_text_int() -> None:
        """Verify that normalize optional text int."""
        result = tests.u.Cli.normalize_required_text(42, default="fallback")
        tests.tm.that(result, eq="42")

    @staticmethod
    def test_normalize_required_text_present() -> None:
        """Verify that normalize required text present."""
        result = tests.u.Cli.normalize_required_text("hello", default="fallback")
        tests.tm.that(result, eq="hello")

    @staticmethod
    def test_normalize_required_text_empty_uses_default() -> None:
        """Verify that normalize required text empty uses default."""
        result = tests.u.Cli.normalize_required_text("  ", default="fallback")
        tests.tm.that(result, eq="fallback")

    @staticmethod
    def test_normalize_required_text_none_uses_default() -> None:
        """Verify that normalize required text none uses default."""
        result = tests.u.Cli.normalize_required_text(None, default="fallback")
        tests.tm.that(result, eq="fallback")
