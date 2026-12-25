"""JSON Schema engine loaded on the first schema validation request.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence
from typing import TYPE_CHECKING

from flext_core import u
from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError
from jsonschema.validators import validator_for

from flext_cli import p, r, t
from flext_cli._utilities import FlextCliUtilitiesJson

if TYPE_CHECKING:
    from pathlib import Path


class FlextCliUtilitiesConfigSchema:
    """Select and run the JSON Schema draft declared by the document."""

    @staticmethod
    def schema_validate(data: t.JsonMapping, schema_path: Path) -> p.Result[bool]:
        """Validate ``data`` against the JSON Schema at ``schema_path`` → ``r[bool]``.

        The schema's own ``$schema`` selects the draft; Draft 2020-12 applies
        only when the schema declares none.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        schema_read = FlextCliUtilitiesJson.json_read(schema_path)
        if schema_read.failure:
            return r[bool].from_failure(schema_read)
        schema = dict(schema_read.value)
        return FlextCliUtilitiesConfigSchema._validated(schema, data)

    @staticmethod
    def _validated(schema: t.JsonMapping, data: t.JsonMapping) -> p.Result[bool]:
        """Apply the document's draft or JSON Schema 2020-12 by default.

        Returns:
            A successful result or the native schema or data error.

        """
        validator_class = validator_for(schema, default=Draft202012Validator)
        return u.try_(
            lambda: FlextCliUtilitiesConfigSchema._run_validator(
                validator_class(schema), data
            ),
            catch=(ValidationError, SchemaError),
            op_name="schema_validate",
        )

    @staticmethod
    def _run_validator(
        validator: p.Cli.JsonSchemaValidator, data: t.JsonMapping
    ) -> bool:
        """Run the selected validator; raise on first violation, else ``True``.

        Returns:
            The resulting ``bool``.

        """
        validator.validate(dict(data))
        return True


__all__: MutableSequence[str] = ["FlextCliUtilitiesConfigSchema"]
