"""Schema-validation runtime: a heavy capability that is its own lazy entry.

``FlextCliSchemaValidation`` is the single owner of the JSON-Schema validation
library for the ``c/t/p/m/u`` implementation modules. It exposes the library's
module once, as ``nodes``, instead of mirroring each class: operations read
``FlextCliSchemaValidation.nodes.<Name>`` when a schema is validated. It is the
only module that imports the library for the facades: the generated package
``__init__`` maps ``FlextCliSchemaValidation`` here (PEP 562), so the library
loads only on first access and no facade composes it (FLEXT ADR-018, no
pre-discovery: a heavy capability is a separate lazy export that never sits in
an eager MRO; ADR-028 Decision 15: the export carries the capability name).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import jsonschema


class FlextCliSchemaValidation:
    """JSON-Schema module read by the config schema validation operation."""

    nodes = jsonschema
    "The library module: validators and errors are read as ``nodes.<Name>``."


__all__: list[str] = ["FlextCliSchemaValidation"]
