"""A rejected value may be a credential: no failure message repeats it.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_tests import tm

from tests import u

if TYPE_CHECKING:
    from pathlib import Path

_REJECTED = "S3CR3T-MARKER"


class TestsFlextCliRejectedValueStaysOut:
    """Public operations that validate what a caller or a document provides."""

    @staticmethod
    def test_yaml_document_that_is_not_a_mapping() -> None:
        """The failure names the rule, not the document's content."""
        result = u.Cli.yaml_parse_documents(f"- {_REJECTED}\n")

        tm.fail(result, has="dict")
        tm.that(result.error, lacks=_REJECTED)

    @staticmethod
    def test_table_data_of_an_unsupported_shape() -> None:
        """The failure names the rule, not the data."""
        result = u.Cli.tables_normalize_data(_REJECTED)

        tm.fail(result)
        tm.that(result.error, lacks=_REJECTED)

    @staticmethod
    def test_table_config_override_of_a_wrong_type() -> None:
        """The failure names the option, not the value given to it."""
        result = u.Cli.tables_resolve_config(show_header=_REJECTED)

        tm.fail(result, has="show_header")
        tm.that(result.error, lacks=_REJECTED)

    @staticmethod
    def test_schema_rejection(tmp_path: Path) -> None:
        """The failure names the path and the rule, not the rejected value."""
        schema = tmp_path / "schema.json"
        schema.write_text(
            '{"type": "object", "properties": {"port": {"type": "integer"}}}',
            encoding="utf-8",
        )

        result = u.Cli.schema_validate({"port": _REJECTED}, schema)

        tm.fail(result, has="port")
        tm.that(result.error, lacks=_REJECTED)
