"""JSON Schema engine loaded on the first schema validation request.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError
from jsonschema.validators import validator_for

from flext_cli import r
from flext_cli._utilities import FlextCliUtilitiesJson

if TYPE_CHECKING:
    from pathlib import Path

    from flext_cli import p, t


class FlextCliUtilitiesSchemaValidation:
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
        validator_class = validator_for(schema, default=Draft202012Validator)
        try:
            validator_class(schema).validate(dict(data))
        except ValidationError as exc:
            # The native error quotes the rejected value, also when it is logged:
            # publish one built from the location and the declared rule only.
            rule = "/".join(map(str, exc.absolute_schema_path))
            message = (
                f"schema_validate failed: {exc.json_path}: rejected by "
                f"{rule}={exc.validator_value!r}"
            )
            return r[bool].fail(
                message,
                exception=ValidationError(
                    message,
                    validator=exc.validator,
                    path=exc.absolute_path,
                    validator_value=exc.validator_value,
                    schema_path=exc.absolute_schema_path,
                ),
            )
        except SchemaError as exc:
            return r[bool].fail_op("schema_validate", exc)
        return r[bool].ok(value=True)


__all__: list[str] = ["FlextCliUtilitiesSchemaValidation"]
