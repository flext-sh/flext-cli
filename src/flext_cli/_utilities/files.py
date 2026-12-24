"""Generic filesystem helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._files import (
    FlextCliUtilitiesFilesBinaryReads,
    FlextCliUtilitiesFilesFormats,
    FlextCliUtilitiesFilesGuardedPublication,
    FlextCliUtilitiesFilesPhysicalDirectories,
    FlextCliUtilitiesFilesTextFormats,
    FlextCliUtilitiesFilesWrites,
)


class FlextCliUtilitiesFiles(
    FlextCliUtilitiesFilesTextFormats,
    FlextCliUtilitiesFilesWrites,
    FlextCliUtilitiesFilesBinaryReads,
    FlextCliUtilitiesFilesFormats,
    FlextCliUtilitiesFilesPhysicalDirectories,
    FlextCliUtilitiesFilesGuardedPublication,
):
    """Public facade for FlextCliUtilitiesFiles."""


__all__: list[str] = ["FlextCliUtilitiesFiles"]
