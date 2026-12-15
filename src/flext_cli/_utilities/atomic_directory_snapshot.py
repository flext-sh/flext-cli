"""Public snapshot owner for descriptor-authenticated empty directories.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
from typing import TYPE_CHECKING

from flext_cli import _utilities

if TYPE_CHECKING:
    from pathlib import Path

    from flext_cli import p


class FlextCliUtilitiesAtomicDirectorySnapshot:
    """Canonical namespace owner."""

    @staticmethod
    def read_authenticated_empty_directory(
        path: Path,
        *,
        required: bool,
    ) -> p.Cli.AtomicDirectoryState:
        """Return exact absence or one stable, physical, empty directory state.

        An optional read of a path whose directory chain is not materialized is
        absence, not failure: no parent exists to authenticate, so the parent
        identity is absent too. A required read, and every write owner, still demand
        one physical, non-aliased parent directory.

        Returns:
            Exact absence or one stable, physical, empty directory state.

        Raises:
            FileNotFoundError: If ``required``.

        """
        path = _utilities.FlextCliUtilitiesAtomicFilePath.validate_atomic_path(path)
        (
            _utilities.FlextCliUtilitiesAtomicDirectoryDescriptor
        ).require_read_capabilities(path)
        if (
            not required
            and (_utilities.FlextCliUtilitiesAtomicFilePath).resolve_parent_path(
                path.parent
            )[0]
            is None
        ):
            return (_utilities.FlextCliUtilitiesAtomicDirectoryModel).from_observed(
                path, None, None
            )
        with (_utilities.FlextCliUtilitiesAtomicFileDescriptor).parent_descriptor(
            path
        ) as parent:
            observed = (
                _utilities.FlextCliUtilitiesAtomicDirectoryState
            ).directory_destination_state(
                path,
                parent=parent,
            )
            if observed is None:
                if required:
                    message = f"required atomic directory is missing: {path}"
                    raise FileNotFoundError(errno.ENOENT, message, path)
                (
                    _utilities.FlextCliUtilitiesAtomicFileDescriptor
                ).assert_parent_unchanged(parent)
                return _utilities.FlextCliUtilitiesAtomicDirectoryModel.from_observed(
                    path,
                    parent.state,
                    None,
                )
            authenticated = (
                _utilities.FlextCliUtilitiesAtomicDirectoryState
            ).read_empty_state(
                parent,
                path,
                observed,
            )
            return _utilities.FlextCliUtilitiesAtomicDirectoryModel.from_observed(
                path,
                parent.state,
                authenticated,
            )


__all__: list[str] = ["FlextCliUtilitiesAtomicDirectorySnapshot"]
