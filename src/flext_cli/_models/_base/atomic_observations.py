"""Typed descriptor-authenticated atomic publication models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import MutableMapping
from pathlib import Path
from typing import Annotated, ClassVar, Self

from flext_core import m

from flext_cli import p, t
from flext_cli._models._base import FlextCliModelsBaseAtomicPaths


class FlextCliModelsBaseAtomicObservations:
    """Declares directory observations, query effects and file publication."""

    class AtomicDirectoryObservations(m.ArbitraryTypesModel):
        """Native observations shared by reference within one verification boundary.

        The maps are filled in place by the verifier; the boundary owner keeps
        one instance and discards it when the boundary ends.
        """

        directories: MutableMapping[Path, t.Port[p.Cli.AtomicDirectoryInventory]] = (
            m.Field(
                default_factory=dict[Path, t.Port[p.Cli.AtomicDirectoryInventory]],
                description="One physical directory inventory per observed path",
            )
        )
        topology: MutableMapping[Path, t.Port[p.Cli.AtomicDirectoryChainPlan]] = (
            m.Field(
                default_factory=dict[Path, t.Port[p.Cli.AtomicDirectoryChainPlan]],
                description="One ancestry plan per observed target",
            )
        )

    class AtomicDirectoryQueryEffects(m.BaseModel):
        """Caller-elected query authority and authenticated publication effects."""

        files: tuple[
            tuple[
                FlextCliModelsBaseAtomicPaths.AtomicFileState,
                FlextCliModelsBaseAtomicPaths.AtomicFileState,
            ],
            ...,
        ] = m.Field(
            default=(), description="Authenticated file effects in this boundary"
        )
        membership_policy: t.StrTuple = m.Field(
            description="Canonical membership policy elected independently of receipts"
        )

    class AtomicFilePublication(m.BaseModel):
        """One guarded live state and its caller-owned staged replacement."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(
            extra="forbid",
            frozen=True,
            arbitrary_types_allowed=True,
        )
        before: Annotated[
            FlextCliModelsBaseAtomicPaths.AtomicFileState,
            m.Field(description="Exact destination state observed during preflight"),
        ]
        replacement: Annotated[
            FlextCliModelsBaseAtomicPaths.AtomicFileState,
            m.Field(description="Exact caller-owned staged replacement state"),
        ]

        @m.model_validator(mode="after")
        def _validate_replacement_state(self) -> Self:
            """Require one complete staged file state or one absent tombstone.

            Returns:
                The resulting ``Self``.

            Raises:
                ValueError: If atomic publication replacement state is incomplete.

            """
            if (self.replacement.content is None) is not (
                self.replacement.mode is None
            ):
                msg = "atomic publication replacement state is incomplete"
                raise ValueError(msg)
            return self


__all__: list[str] = ["FlextCliModelsBaseAtomicObservations"]
