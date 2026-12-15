"""Public hashing, auto-loading, and directory lifecycle contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

import flext_cli
import tests

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliFileDerivedContracts:
    """Observable behavior derived from the canonical public file surface."""

    @staticmethod
    def test_sha256_content_returns_hex_digest() -> None:
        """Return one SHA-256 hexadecimal digest for text content."""
        tests.tm.that(len(tests.u.Cli.sha256_content("hello")), eq=64)

    @staticmethod
    def test_sha256_file_matches_content_digest(tmp_path: Path) -> None:
        """Keep file and content SHA-256 operations equivalent."""
        path = tmp_path / "data.txt"
        path.write_text("hello", encoding="utf-8")

        tests.tm.that(
            tests.u.Cli.sha256_file(path), eq=tests.u.Cli.sha256_content("hello")
        )

    @staticmethod
    @pytest.mark.parametrize(
        ("filename", "payload"),
        [("data.json", '{"a": 1}'), ("data.yaml", "a: 1\n")],
    )
    def test_load_file_auto_dict_reads_supported_mappings(
        tmp_path: Path,
        filename: str,
        payload: str,
    ) -> None:
        """Load supported serialized mappings through the service facade."""
        path = tmp_path / filename
        path.write_text(payload, encoding="utf-8")

        result = flext_cli.cli.load_file_auto_dict(path)

        tests.tm.ok(result, eq={"a": 1})

    @staticmethod
    def test_load_file_auto_dict_rejects_unsupported_extension(
        tmp_path: Path,
    ) -> None:
        """Reject auto-loading when the serialization owner is unknown."""
        path = tmp_path / "data.xml"
        path.write_text("<root/>", encoding="utf-8")

        tests.tm.fail(flext_cli.cli.load_file_auto_dict(path))

    @staticmethod
    def test_load_file_auto_dict_rejects_non_mapping_payload(
        tmp_path: Path,
    ) -> None:
        """Reject a supported document whose root is not a mapping."""
        path = tmp_path / "list.json"
        path.write_text("[1,2,3]", encoding="utf-8")

        tests.tm.fail(flext_cli.cli.load_file_auto_dict(path))

    @staticmethod
    def test_create_and_remove_temporary_directory(tmp_path: Path) -> None:
        """Round-trip a temporary directory through public lifecycle helpers."""
        result = tests.u.Cli.files_create_temporary_directory(
            prefix="flext-cli-test-",
            parent_path=tmp_path,
        )

        tests.tm.ok(result)
        tests.tm.ok(result.value.is_dir())
        tests.tm.that(result.value.parent, eq=tmp_path)
        tests.tm.ok(tests.u.Cli.files_remove_directory(result.value))
        tests.tm.fail(result.value.exists())

    @staticmethod
    def test_copy_directory_respects_dirs_exist_ok(tmp_path: Path) -> None:
        """Require explicit authorization before merging directory content."""
        source = tmp_path / "source"
        source.mkdir()
        (source / "payload.txt").write_text("new", encoding="utf-8")
        destination = tmp_path / "destination"
        destination.mkdir()
        (destination / "existing.txt").write_text("old", encoding="utf-8")

        tests.tm.fail(tests.u.Cli.files_copy_directory(source, destination))
        tests.tm.ok(
            tests.u.Cli.files_copy_directory(source, destination, dirs_exist_ok=True)
        )
        tests.tm.that(
            (destination / "payload.txt").read_text(encoding="utf-8"), eq="new"
        )
        tests.tm.that(
            (destination / "existing.txt").read_text(encoding="utf-8"), eq="old"
        )

    @staticmethod
    def test_remove_directory_rejects_regular_file(tmp_path: Path) -> None:
        """Preserve a regular file passed to the directory-removal API."""
        path = tmp_path / "not-a-directory.txt"
        path.write_text("content", encoding="utf-8")

        tests.tm.fail(tests.u.Cli.files_remove_directory(path))
        tests.tm.ok(path.exists())
