"""Planning and guarded materialization for missing directory chains.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import errno
from pathlib import Path
from typing import TYPE_CHECKING

from flext_cli import m
from flext_cli._utilities import (
    FlextCliUtilitiesAtomicDirectoryCreate,
    FlextCliUtilitiesAtomicDirectoryDescriptor,
    FlextCliUtilitiesAtomicDirectorySnapshot,
    FlextCliUtilitiesAtomicFileMode,
    FlextCliUtilitiesAtomicParentDescriptor,
)

if TYPE_CHECKING:
    from collections.abc import MutableSequence, Sequence

    from flext_cli import p, t


class FlextCliUtilitiesAtomicDirectoryChain:
    """Canonical namespace owner."""

    @staticmethod
    def plan_directory_chain(target: t.Cli.TextPath) -> p.Cli.AtomicDirectoryChainPlan:
        """Snapshot one physical anchor and every descendant observed absent.

        Returns:
            The resulting ``m.Cli.AtomicDirectoryChainPlan``.

        """
        path = Path(target)
        anchor, state, ancestry, missing = (
            FlextCliUtilitiesAtomicParentDescriptor.inspect_directory_chain(
                path,
            )
        )
        return m.Cli.AtomicDirectoryChainPlan(
            target=path,
            anchor_path=anchor,
            anchor_device=state.st_dev,
            anchor_inode=state.st_ino,
            anchor_ancestry=ancestry,
            directories=missing,
        )

    @staticmethod
    def verify_guarded_directory_chain(
        plan: p.Cli.AtomicDirectoryChainPlan,
        created: Sequence[p.Cli.AtomicDirectoryState],
    ) -> None:
        """Verify original ancestry and the exact ordered creation receipts.

        Raises:
            OSError: If receipts differ from the plan or physical ancestry changed.

        """
        # Consumers retain the original plan; a fresh snapshot grants no authority.

        if tuple(state.path for state in created) != plan.directories:
            message = "directory-chain receipts differ from the original plan"
            raise OSError(errno.EINVAL, message, plan.target)
        parent = (plan.anchor_device, plan.anchor_inode)
        identities: list[tuple[int, int]] = []
        for state in created:
            FlextCliUtilitiesAtomicDirectoryChain._require_planned_parent(
                state.path, state, parent
            )
            parent = FlextCliUtilitiesAtomicDirectoryChain._require_created_identity(
                state
            )
            identities.append(parent)
        descriptor = FlextCliUtilitiesAtomicParentDescriptor
        expected = (*plan.anchor_ancestry, *identities)
        with descriptor.physical_directory(plan.target) as observed:
            if observed.ancestry != expected:
                message = "provisioned directory-chain ancestry changed"
                raise OSError(errno.ESTALE, message, plan.target)
            descriptor.verify_lineage(plan.target, observed.lineage, expected)

    @staticmethod
    def create_guarded_directory_chain(
        plan: p.Cli.AtomicDirectoryChainPlan,
        *,
        permission_mode: int,
        created: MutableSequence[p.Cli.AtomicDirectoryState],
        durable: bool = True,
    ) -> Sequence[p.Cli.AtomicDirectoryState]:
        """Create planned levels while retaining every completed effect.

        The caller-owned collection records progress before the next native
        operation. A failure never removes a successfully created level.
        ``durable=False`` skips each level's directory and parent fsync.

        Returns:
            The resulting ``Sequence[p.Cli.AtomicDirectoryState]``.

        Raises:
            OSError: If ``mode is None``.

        """
        mode = FlextCliUtilitiesAtomicFileMode.validate_mode(
            permission_mode,
            label="permission_mode",
        )
        if mode is None:
            message = "permission_mode is required for directory-chain creation"
            raise OSError(errno.EINVAL, message, plan.target)
        (
            FlextCliUtilitiesAtomicDirectoryDescriptor
        ).require_directory_create_capabilities(
            plan.target,
        )
        FlextCliUtilitiesAtomicDirectoryChain._require_anchor(plan)
        initial_count = len(created)
        try:
            FlextCliUtilitiesAtomicDirectoryChain._create_chained_directories(
                plan,
                mode,
                created,
                (plan.anchor_device, plan.anchor_inode),
                durable=durable,
            )
        except BaseException as operation_error:
            for state in created[initial_count:]:
                operation_error.add_note(
                    f"created directory receipt: {state.model_dump_json()}",
                )
            raise
        return tuple(created[initial_count:])

    @staticmethod
    def _create_chained_directories(
        plan: p.Cli.AtomicDirectoryChainPlan,
        mode: int,
        created: MutableSequence[p.Cli.AtomicDirectoryState],
        expected_parent: tuple[int, int],
        *,
        durable: bool,
    ) -> MutableSequence[p.Cli.AtomicDirectoryState]:
        """Create each planned directory, advancing the expected identity.

        Returns:
            The created directory states in plan order.

        """
        for directory in plan.directories:
            snapshot = FlextCliUtilitiesAtomicDirectorySnapshot
            before = snapshot.read_authenticated_empty_directory(
                directory,
                required=False,
            )
            FlextCliUtilitiesAtomicDirectoryChain._require_planned_parent(
                directory,
                before,
                expected_parent,
            )
            create = FlextCliUtilitiesAtomicDirectoryCreate
            state = create.create_guarded_empty_directory(
                before,
                permission_mode=mode,
                durable=durable,
            )
            created.append(state)
            expected_parent = (
                FlextCliUtilitiesAtomicDirectoryChain._require_created_identity(
                    state,
                )
            )
        return created

    @staticmethod
    def _require_anchor(plan: p.Cli.AtomicDirectoryChainPlan) -> None:
        with FlextCliUtilitiesAtomicParentDescriptor.physical_directory(
            plan.anchor_path,
        ) as current:
            if (current.state.st_dev, current.state.st_ino) != (
                plan.anchor_device,
                plan.anchor_inode,
            ) or current.ancestry != plan.anchor_ancestry:
                message = f"atomic directory-chain anchor changed: {plan.anchor_path}"
                raise OSError(errno.ESTALE, message, plan.anchor_path)

    @staticmethod
    def _require_planned_parent(
        path: Path, state: p.Cli.AtomicDirectoryState, expected: tuple[int, int]
    ) -> None:
        if (state.parent_device, state.parent_inode) != expected:
            message = f"atomic directory-chain parent changed: {path}"
            raise OSError(errno.ESTALE, message, path)

    @staticmethod
    def _require_created_identity(
        state: p.Cli.AtomicDirectoryState,
    ) -> tuple[int, int]:
        if state.device is None or state.inode is None:
            message = f"created directory has no physical identity: {state.path}"
            raise OSError(errno.EINVAL, message, state.path)
        return state.device, state.inode


__all__: list[str] = ["FlextCliUtilitiesAtomicDirectoryChain"]
