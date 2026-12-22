# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Cli. Utilities. Files package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli._utilities._files.binary_reads import (
        FlextCliUtilitiesFilesBinaryReads,
    )
    from flext_cli._utilities._files.formats import FlextCliUtilitiesFilesFormats
    from flext_cli._utilities._files.guarded_publication import (
        FlextCliUtilitiesFilesGuardedPublication,
    )
    from flext_cli._utilities._files.native_results import (
        FlextCliUtilitiesFilesNativeResults,
    )
    from flext_cli._utilities._files.physical_directories import (
        FlextCliUtilitiesFilesPhysicalDirectories,
    )
    from flext_cli._utilities._files.text_formats import (
        FlextCliUtilitiesFilesTextFormats,
    )
    from flext_cli._utilities._files.writes import FlextCliUtilitiesFilesWrites


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextCliUtilitiesFilesBinaryReads": ".binary_reads",
    "FlextCliUtilitiesFilesFormats": ".formats",
    "FlextCliUtilitiesFilesGuardedPublication": ".guarded_publication",
    "FlextCliUtilitiesFilesNativeResults": ".native_results",
    "FlextCliUtilitiesFilesPhysicalDirectories": ".physical_directories",
    "FlextCliUtilitiesFilesTextFormats": ".text_formats",
    "FlextCliUtilitiesFilesWrites": ".writes",
}
__all__ = (
    "FlextCliUtilitiesFilesBinaryReads",
    "FlextCliUtilitiesFilesFormats",
    "FlextCliUtilitiesFilesGuardedPublication",
    "FlextCliUtilitiesFilesNativeResults",
    "FlextCliUtilitiesFilesPhysicalDirectories",
    "FlextCliUtilitiesFilesTextFormats",
    "FlextCliUtilitiesFilesWrites",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
