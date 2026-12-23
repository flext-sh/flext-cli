"""Generic guarded publication helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import traceback
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from flext_cli import c, p, r, t
from flext_cli._utilities import FlextCliUtilitiesAtomicFile
from flext_cli._utilities._files import (
    FlextCliUtilitiesFilesBinaryReads,
    FlextCliUtilitiesFilesNativeResults,
)

if TYPE_CHECKING:
    from collections.abc import Sequence

    from flext_cli import m


class FlextCliUtilitiesFilesGuardedPublication:
    """Creates and verifies guarded binary files."""

    @staticmethod
    def atomic_create_binary_file_guarded(
        file_path: t.Cli.TextPath,
        data: bytes,
        *,
        options: m.Cli.AtomicWriteOptions,
        max_bytes: int | None = None,
    ) -> p.Result[p.Cli.AtomicFileState]:
        """Create one absent file and return its authenticated published state.

        ``max_bytes`` rejects oversized ``data`` and ``options.owner_uid``
        rejects a parent owned by another uid, both before any effect. The
        returned state retains the original publication proof under those same
        guards. ``options`` carries the mode, owner and durability declaration
        (``SCRATCH`` skips fsync); the absent precondition is this call's own.

        Returns:
            The resulting ``p.Result[p.Cli.AtomicFileState]``.

        """
        if max_bytes is not None and len(data) > max_bytes:
            return r[p.Cli.AtomicFileState].fail(
                f"atomic create content exceeds {max_bytes} bytes: {file_path}",
            )
        before = FlextCliUtilitiesFilesBinaryReads.atomic_read_binary_file_state(
            file_path,
            required=False,
            owner_uid=options.owner_uid,
        )
        if before.failure:
            return r[p.Cli.AtomicFileState].from_failure(before)
        if before.value.content is not None:
            return r[p.Cli.AtomicFileState].fail(
                f"atomic create destination already exists: {before.value.path}",
            )
        # Return this publication's proof, never a later path observation.
        return FlextCliUtilitiesFilesNativeResults.native_result(
            FlextCliUtilitiesAtomicFile.write_atomic_state,
            c.Cli.ERR_BINARY_WRITE_FAILED,
        )(
            before.value.path,
            data,
            options.model_copy(update={"expected_state": before.value}),
        )

    @staticmethod
    def atomic_verify_binary_file_states(
        expected_states: Sequence[p.Cli.AtomicFileState],
        *,
        read_only_states: Sequence[p.Cli.AtomicFileState] = (),
        nonsecret_source_paths: Sequence[Path] = (),
    ) -> p.Result[Literal[True]]:
        """Verify one coherent set of physical file states without reread fallback.

        Callers may explicitly attest nonsecret Python source paths for byte
        type, length and SHA256 failure diagnostics. Other files never expose
        payloads or digests, even if included in that allowlist.
        Destinations retain complete physical identity. Read-only observations
        retain bytes, permissions, absence and parent identity while allowing
        replacement of an otherwise identical regular file's inode.

        Returns:
            Exactly ``True`` on successful verification, otherwise a failed result.

        """
        strict_paths = {state.path for state in expected_states}
        by_path: dict[t.Cli.TextPath, p.Cli.AtomicFileState] = {}
        for expected in (*expected_states, *read_only_states):
            existing = by_path.get(expected.path)
            if existing is not None and not (
                FlextCliUtilitiesFilesGuardedPublication._same_file_observation(
                    existing, expected, identity=expected.path in strict_paths
                )
            ):
                return r[Literal[True]].fail(
                    f"atomic source has conflicting snapshots: {expected.path}",
                )
            by_path[expected.path] = expected
        for expected in by_path.values():
            observed = (
                FlextCliUtilitiesFilesBinaryReads
            ).atomic_read_binary_file_state(
                expected.path,
            )
            if observed.failure:
                return r[Literal[True]].from_failure(observed)
            if not FlextCliUtilitiesFilesGuardedPublication._same_file_observation(
                expected, observed.value, identity=expected.path in strict_paths
            ):
                source_path = Path(expected.path)
                diagnostics = (
                    FlextCliUtilitiesFilesGuardedPublication._content_diagnostic(
                        "expected", expected.content
                    )
                    + FlextCliUtilitiesFilesGuardedPublication._content_diagnostic(
                        "observed", observed.value.content
                    )
                    if source_path in nonsecret_source_paths
                    and source_path.suffix in {".py", ".pyi"}
                    else ""
                )
                return r[Literal[True]].fail(
                    f"atomic source changed: {expected.path}; "
                    f"content_changed={observed.value.content != expected.content}; "
                    f"same_model_type={type(observed.value) is type(expected)}; "
                    f"expected={expected.model_dump(exclude={'content'})}; "
                    f"observed={observed.value.model_dump(exclude={'content'})}"
                    f"{diagnostics}; verification_callers="
                    + " <- ".join(
                        f"{frame.filename}:{frame.lineno}:{frame.name}"
                        for frame in traceback.extract_stack(limit=8)[:-1]
                    )
                )
        return r[Literal[True]].ok(value=True)

    @staticmethod
    def _same_file_observation(
        expected: p.Cli.AtomicFileState,
        observed: p.Cli.AtomicFileState,
        *,
        identity: bool,
    ) -> bool:
        """Compare native witnesses with only read-only leaf inode independence.

        Returns:
            Whether the observations agree for their declared publication role.

        """
        if identity:
            return expected == observed
        return expected.model_dump(exclude={"inode"}) == observed.model_dump(
            exclude={"inode"}
        )

    @staticmethod
    def _content_diagnostic(label: str, content: bytes | None) -> str:
        """Describe one attested source payload by type, length and digest only.

        Returns:
            The diagnostic suffix for ``label``.

        """
        digest = (
            FlextCliUtilitiesFilesBinaryReads.sha256_bytes(content)
            if content is not None
            else None
        )
        length = len(content) if content is not None else None
        return (
            f"; {label}_content_type={type(content).__name__}"
            f"; {label}_content_length={length}"
            f"; {label}_content_sha256={digest}"
        )


__all__: list[str] = ["FlextCliUtilitiesFilesGuardedPublication"]
