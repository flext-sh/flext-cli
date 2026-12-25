"""Dependency graph checks on the standard library, shared by the graph parts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

    from flext_cli import t


class FlextCliUtilitiesDagModel:
    """Order the edges, name the unknown references and explain a cycle.

    ``edges`` maps every node to the nodes it depends on.
    """

    @staticmethod
    def dag_unknown(edges: t.Cli.DagEdges) -> Sequence[str]:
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
    def dag_links(edges: t.Cli.DagEdges) -> dict[str, list[str]]:
        """Order the nodes and their dependencies for a deterministic graph.

        Returns:
            The sorted dependencies of every sorted node.

        """
        return {node: sorted(edges[node]) for node in sorted(edges)}

    @staticmethod
    def dag_cycle(edges: t.Cli.DagEdges) -> str:
        """Explain the first cycle of a graph the caller proved closed.

        The path starts and ends at the smallest node that any cycle holds,
        leaves through its smallest dependency that returns to it, and is the
        shortest one from there.

        Returns:
            The ``cyclic dependency graph: a -> ... -> a`` message.

        Raises:
            ValueError: If the graph holds no cycle.

        """
        links = FlextCliUtilitiesDagModel.dag_links(edges)
        for start, successors in links.items():
            for successor in successors:
                parents = {successor: start}
                reached = [successor]
                for node in reached:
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


__all__: tuple[str, ...] = ("FlextCliUtilitiesDagModel",)
