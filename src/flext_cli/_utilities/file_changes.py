"""Publish planned file changes through one shared owner.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_cli._utilities._file_changes import FlextCliUtilitiesFileChangesPublish


class FlextCliUtilitiesFileChanges(FlextCliUtilitiesFileChangesPublish):
    """Publish planned file changes through one shared owner."""


__all__: tuple[str, ...] = ("FlextCliUtilitiesFileChanges",)
