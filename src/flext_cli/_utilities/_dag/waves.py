"""Dependency waves and order on the standard library — ``u.Cli.dag_waves``.

Waves are the hot query: configuration validation proves acyclicity through
them on every import. ``graphlib`` answers it without loading the NetworkX
engine.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections import deque
from collections.abc import Sequence
from graphlib import CycleError, TopologicalSorter
from typing import TYPE_CHECKING

from flext_cli import r

if TYPE_CHECKING:
    from flext_cli import p, t


class FlextCliUtilitiesDagWaves:
    """Dependency-first waves and their flattened order."""

    @staticmethod
    def dag_waves(edges: t.Cli.DagEdges) -> p.Result[Sequence[Sequence[str]]]:
        """Split a closed dependency graph into dependency-first waves.

        Wave ``n`` holds only nodes whose dependencies all live in earlier
        waves; each wave is sorted.

        Returns:
            The waves, or the failure naming the unknown references or the
            cycle path.

        """
        unknown = FlextCliUtilitiesDagWaves._dag_unknown(edges)
        if unknown:
            return r[Sequence[Sequence[str]]].fail(
                "dependency graph references names outside the graph: "
                + ", ".join(unknown),
            )
        sorter = TopologicalSorter(FlextCliUtilitiesDagWaves._dag_links(edges))
        try:
            sorter.prepare()
        except CycleError:
            return r[Sequence[Sequence[str]]].fail(
                FlextCliUtilitiesDagWaves._dag_cycle(edges),
            )
        waves: list[tuple[str, ...]] = []
        while sorter.is_active():
            wave = tuple(sorted(sorter.get_ready()))
            waves.append(wave)
            sorter.done(*wave)
        return r[Sequence[Sequence[str]]].ok(tuple(waves))

    @staticmethod
    def dag_order(edges: t.Cli.DagEdges) -> p.Result[Sequence[str]]:
        """Return the closed graph's nodes dependencies-first, wave by wave.

        Returns:
            The flattened waves, or the first graph failure.

        """
        return FlextCliUtilitiesDagWaves.dag_waves(edges).map(
            lambda waves: tuple(node for wave in waves for node in wave),
        )

    @staticmethod
    def _dag_unknown(edges: t.Cli.DagEdges) -> Sequence[str]:
        """Return every referenced dependency that is not a declared node.

        Returns:
            The unknown references, sorted.

        """
        return sorted({
            dependency
            for dependencies in edges.values()
            for dependency in dependencies
            if dependency not in edges
        })

    @staticmethod
    def _dag_links(edges: t.Cli.DagEdges) -> dict[str, list[str]]:
        """Order the nodes and their dependencies for a deterministic graph.

        Returns:
            The sorted dependencies of every sorted node.

        """
        return {node: sorted(edges[node]) for node in sorted(edges)}

    @staticmethod
    def _dag_cycle(edges: t.Cli.DagEdges) -> str:
        """Explain the first cycle of a graph the caller proved closed.

        The path starts and ends at the smallest node that any cycle holds,
        leaves through its smallest dependency that returns to it, and is the
        shortest one from there.

        Returns:
            The ``cyclic dependency graph: a -> ... -> a`` message.

        Raises:
            ValueError: If the graph holds no cycle.

        """
        links = FlextCliUtilitiesDagWaves._dag_links(edges)
        for start, successors in links.items():
            for successor in successors:
                parents = {successor: start}
                reached = deque([successor])
                while reached:
                    node = reached.popleft()
                    for dependency in links[node]:
                        if dependency not in parents:
                            parents[dependency] = node
                            reached.append(dependency)
                if start in parents:
                    path = [start]
                    while path[-1] != successor:
                        path.append(parents[path[-1]])
                    return "cyclic dependency graph: " + " -> ".join(
                        (start, *reversed(path)),
                    )
        msg = "dependency graph holds no cycle to explain"
        raise ValueError(msg)


__all__: tuple[str, ...] = ("FlextCliUtilitiesDagWaves",)
