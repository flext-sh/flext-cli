"""JSON Schema engine loaded on the first schema validation request.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence

from flext_core import u
from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError
from jsonschema.validators import validator_for

from flext_cli import p, t


class FlextCliSchemaValidator:
    """Select and run the JSON Schema draft declared by the document."""

    @staticmethod
    def validate(schema: t.JsonMapping, data: t.JsonMapping) -> p.Result[bool]:
        """Apply the document's draft or JSON Schema 2020-12 by default.

        Returns:
            A successful result or the native schema or data error.

        """
        validator_class = validator_for(schema, default=Draft202012Validator)
        return u.try_(
            lambda: FlextCliSchemaValidator._run_validator(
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


__all__: MutableSequence[str] = ["FlextCliSchemaValidator"]
