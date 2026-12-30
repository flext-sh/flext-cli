"""JSON Schema engine loaded on the first schema validation request.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableSequence

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError
from jsonschema.validators import validator_for

from flext_cli import p, r, t


class FlextCliSchemaValidator:
    """Select and run the JSON Schema draft declared by the document."""

    @staticmethod
    def validate(schema: t.JsonMapping, data: t.JsonMapping) -> p.Result[bool]:
        """Apply the document's draft or JSON Schema 2020-12 by default.

        Returns:
            A successful result or the native schema or data error.

        """
        validator_class = validator_for(schema, default=Draft202012Validator)
        try:
            validator_class(schema).validate(dict(data))
        except (ValidationError, SchemaError) as exc:
            return r[bool].fail_op("schema_validate", exc)
        return r[bool].ok(value=True)


__all__: MutableSequence[str] = ["FlextCliSchemaValidator"]
