"""A CLI process builds large object graphs without constant collection.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys

from flext_infra import FlextInfraTestRunner

from tests import c, m, tm, u

_PROBE = """
import gc
from flext_cli import FlextCliProcess

def entry():
    before = sum(row["collections"] for row in gc.get_stats())
    graph = [[index] for index in range(200_000)]
    after = sum(row["collections"] for row in gc.get_stats())
    print("collections", after - before, len(graph))
    cycle = []
    cycle.append(cycle)
    print("collector", gc.isenabled())
    return 0

FlextCliProcess.process_main(entry)
"""
# The default threshold of the interpreter collects about a hundred times here.
_MAX_COLLECTIONS = 10


class TestsFlextCliProcessMainCollection:
    """``process_main`` sets the pace of the garbage collector."""

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.slow
    def test_a_growing_graph_is_not_scanned_again_and_again() -> None:
        """The collector stays on, but runs a few times for 200 000 objects."""
        output = tm.ok(u.Cli.run((sys.executable, "-c", _PROBE), m.Cli.RunRequest()))
        lines = output.stdout.split("\n")
        tm.that(output.outcome.raw_return_code, eq=c.Cli.EXIT_CODE_SUCCESS)
        tm.that(int(lines[0].split()[1]) <= _MAX_COLLECTIONS, eq=True, msg=lines[0])
        tm.that(lines[1], eq="collector True")
