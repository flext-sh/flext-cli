# AUTO-GENERATED FILE — Regenerate with: make check
"""Lightweight public utility boundary for dependency graphs.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

    from flext_cli import p, t


class _FlextCliUtilitiesDagGraph:
    """Calls to ``FlextCliUtilitiesDagGraph``."""

    @staticmethod
    def dag_closure(
        edges: t.Cli.DagEdges,
        roots: frozenset[str],
    ) -> p.Result[frozenset[str]]:
        """Return the roots together with every transitive dependency.

        The part documents the rest.

        """
        from flext_cli._utilities._dag import FlextCliUtilitiesDagGraph

        part = FlextCliUtilitiesDagGraph
        return part.dag_closure(edges, roots)

    @staticmethod
    def dag_strongly_connected(
        edges: t.Cli.DagEdges,
    ) -> Sequence[frozenset[str]]:
        """Return every strongly connected component, deterministically sorted.

        The part documents the rest.

        """
        from flext_cli._utilities._dag import FlextCliUtilitiesDagGraph

        part = FlextCliUtilitiesDagGraph
        return part.dag_strongly_connected(edges)


class _FlextCliUtilitiesDagWaves:
    """Calls to ``FlextCliUtilitiesDagWaves``."""

    @staticmethod
    def dag_order(edges: t.Cli.DagEdges) -> p.Result[Sequence[str]]:
        """Return the closed graph's nodes dependencies-first, wave by wave.

        The part documents the rest.

        """
        from flext_cli._utilities._dag import FlextCliUtilitiesDagWaves

        part = FlextCliUtilitiesDagWaves
        return part.dag_order(edges)

    @staticmethod
    def dag_waves(edges: t.Cli.DagEdges) -> p.Result[Sequence[Sequence[str]]]:
        """Split a closed dependency graph into dependency-first waves.

        Returns:
            The result of the part.

        """
        from flext_cli._utilities._dag import FlextCliUtilitiesDagWaves

        part = FlextCliUtilitiesDagWaves
        return part.dag_waves(edges)


class FlextCliUtilitiesDag(_FlextCliUtilitiesDagGraph, _FlextCliUtilitiesDagWaves):
    """Route waves/order to the standard library and the rest to NetworkX.

    Waves and order run on every configuration validation, so they never load
    the NetworkX engine; closure and components load it on first use.
    """


__all__: list[str] = ["FlextCliUtilitiesDag"]
