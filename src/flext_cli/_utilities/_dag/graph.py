"""NetworkX-backed dependency graph queries — closure and components.

The engine loads only for these queries.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import networkx as nx

from flext_cli import r, t
from flext_cli._utilities._dag import FlextCliUtilitiesDagWaves

if TYPE_CHECKING:
    from collections.abc import Sequence

    from flext_cli import p


class FlextCliUtilitiesDagGraph:
    """Dependency graphs: closure and strongly connected components.

    ``edges`` maps every node to the nodes it depends on. Closure requires a
    closed graph: a dependency that is not itself a key is a typed failure.
    """

    @staticmethod
    def dag_closure(
        edges: t.Cli.DagEdges,
        roots: frozenset[str],
    ) -> p.Result[frozenset[str]]:
        """Return the roots together with every transitive dependency.

        Returns:
            The closure, or the failure naming unknown roots or references.

        """
        outside = FlextCliUtilitiesDagWaves._dag_unknown(edges)
        if outside:
            return r[frozenset[str]].fail(
                "dependency graph references names outside the graph: "
                + ", ".join(outside),
            )
        unknown = sorted(roots.difference(edges))
        if unknown:
            return r[frozenset[str]].fail(
                "dependency closure roots are outside the graph: " + ", ".join(unknown),
            )
        graph = nx.DiGraph(FlextCliUtilitiesDagWaves._dag_links(edges))
        return r[frozenset[str]].ok(
            frozenset(
                node for root in roots for node in nx.dfs_preorder_nodes(graph, root)
            ),
        )

    @staticmethod
    def dag_strongly_connected(
        edges: t.Cli.DagEdges,
    ) -> Sequence[frozenset[str]]:
        """Return every strongly connected component, deterministically sorted.

        This query inspects arbitrary graphs: a reference outside the keys
        becomes a node of its own.

        Returns:
            The components ordered by their sorted members.

        """
        graph = nx.DiGraph(FlextCliUtilitiesDagWaves._dag_links(edges))
        return tuple(
            sorted(
                (
                    frozenset(component)
                    for component in nx.strongly_connected_components(graph)
                ),
                key=sorted,
            ),
        )


__all__: tuple[str, ...] = ("FlextCliUtilitiesDagGraph",)
