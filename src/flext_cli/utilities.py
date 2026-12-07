# AUTO-GENERATED FILE — Regenerate with: make check
"""FLEXT CLI utility facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_core import FlextUtilities

from flext_cli._utilities import (
    FlextCliUtilitiesAtomicDirectoryChain,
    FlextCliUtilitiesAtomicDirectoryCleanup,
    FlextCliUtilitiesAtomicDirectoryCreate,
    FlextCliUtilitiesAtomicDirectoryDelete,
    FlextCliUtilitiesAtomicDirectoryDescriptor,
    FlextCliUtilitiesAtomicDirectoryModel,
    FlextCliUtilitiesAtomicDirectoryNoreplace,
    FlextCliUtilitiesAtomicDirectoryPublish,
    FlextCliUtilitiesAtomicDirectorySnapshot,
    FlextCliUtilitiesAtomicDirectoryState,
    FlextCliUtilitiesAtomicFile,
    FlextCliUtilitiesAtomicFileCleanup,
    FlextCliUtilitiesAtomicFileDelete,
    FlextCliUtilitiesAtomicFileDescriptor,
    FlextCliUtilitiesAtomicFileDurability,
    FlextCliUtilitiesAtomicFileMode,
    FlextCliUtilitiesAtomicFileModel,
    FlextCliUtilitiesAtomicFilePath,
    FlextCliUtilitiesAtomicFilePublish,
    FlextCliUtilitiesAtomicFilePublishChecks,
    FlextCliUtilitiesAtomicFileRead,
    FlextCliUtilitiesAtomicFileSnapshot,
    FlextCliUtilitiesAtomicFileState,
    FlextCliUtilitiesAtomicFileTemporary,
    FlextCliUtilitiesAtomicParentDescriptor,
    FlextCliUtilitiesAtomicParentFailure,
    FlextCliUtilitiesAtomicSymlinkPublish,
    FlextCliUtilitiesAtomicSymlinkState,
    FlextCliUtilitiesAtomicTreeCleanup,
    FlextCliUtilitiesAtomicTreeDarwin,
    FlextCliUtilitiesAtomicTreeDescriptor,
    FlextCliUtilitiesAtomicTreeInventory,
    FlextCliUtilitiesCli,
    FlextCliUtilitiesOptionBuilder,
)


class FlextCliUtilities(FlextUtilities):
    """CLI utility facade composed from internal utility mixins."""

    class Cli(
        FlextCliUtilitiesAtomicDirectoryChain,
        FlextCliUtilitiesAtomicDirectoryCleanup,
        FlextCliUtilitiesAtomicDirectoryCreate,
        FlextCliUtilitiesAtomicDirectoryDelete,
        FlextCliUtilitiesAtomicDirectoryDescriptor,
        FlextCliUtilitiesAtomicDirectoryModel,
        FlextCliUtilitiesAtomicDirectoryNoreplace,
        FlextCliUtilitiesAtomicDirectoryPublish,
        FlextCliUtilitiesAtomicDirectorySnapshot,
        FlextCliUtilitiesAtomicDirectoryState,
        FlextCliUtilitiesAtomicFile,
        FlextCliUtilitiesAtomicFileCleanup,
        FlextCliUtilitiesAtomicFileDelete,
        FlextCliUtilitiesAtomicFileDescriptor,
        FlextCliUtilitiesAtomicFileDurability,
        FlextCliUtilitiesAtomicFileMode,
        FlextCliUtilitiesAtomicFileModel,
        FlextCliUtilitiesAtomicFilePath,
        FlextCliUtilitiesAtomicFilePublish,
        FlextCliUtilitiesAtomicFilePublishChecks,
        FlextCliUtilitiesAtomicFileRead,
        FlextCliUtilitiesAtomicFileSnapshot,
        FlextCliUtilitiesAtomicFileState,
        FlextCliUtilitiesAtomicFileTemporary,
        FlextCliUtilitiesAtomicParentDescriptor,
        FlextCliUtilitiesAtomicParentFailure,
        FlextCliUtilitiesAtomicSymlinkPublish,
        FlextCliUtilitiesAtomicSymlinkState,
        FlextCliUtilitiesAtomicTreeCleanup,
        FlextCliUtilitiesAtomicTreeDarwin,
        FlextCliUtilitiesAtomicTreeDescriptor,
        FlextCliUtilitiesAtomicTreeInventory,
        FlextCliUtilitiesCli,
        FlextCliUtilitiesOptionBuilder,
    ):
        """CLI utility namespace."""


u = FlextCliUtilities
FlextCliUtilities.Cli.logging = FlextCliUtilities.Cli
# Law 8: TRACE is DEBUG with the call stack (trace stack).
import traceback as _fleet_traceback


def _fleet_cli_trace(cls, msg, detail=None):
    """Emit a TRACE line (DEBUG) followed by the current call stack."""
    cls.emit_raw(f"TRACE: {msg}\n")
    if detail:
        cls.emit_raw(f"  {detail}\n")
    cls.emit_raw("".join(_fleet_traceback.format_stack()[-6:-1]))


FlextCliUtilities.Cli.trace = classmethod(_fleet_cli_trace)

__all__: list[str] = ["FlextCliUtilities", "FlextCliUtilitiesCli", "u"]
