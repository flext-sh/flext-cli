"""Stdin inheritance contract for runtime command execution.

A caller that re-runs an interactive invocation (a changed loader environment,
for example) hands its own stdin to the child with ``inherit_stdin``; the
default keeps the child on the null device. The parent here is a real outer
process whose stdin is a pipe fed through ``input_data``; the inner child is
launched by that parent through the same public ``u.Cli`` facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys

import flext_infra

import tests
from tests import c

_READER = "import sys; sys.stdout.write(sys.stdin.read())"
_PARENT = (
    "import sys\n"
    "from flext_cli import m, p, u\n"
    "out = u.Cli.run(\n"
    "    [sys.executable, '-c', sys.argv[1]],\n"
    "    m.Cli.RunRequest(check=False, inherit_stdin=sys.argv[2] == 'inherit'),\n"
    ").unwrap()\n"
    "sys.stdout.write(out.stdout)\n"
    "raise SystemExit(out.exit_code)\n"
)
_PAYLOAD = "operator-typed line\n"


class TestsFlextCliRuntimeInheritStdin:
    """u.Cli children read the caller's stdin only when asked to."""

    @staticmethod
    def _child_view(mode: str) -> str:
        """Return what the inner child read from its stdin.

        Returns:
            The inner child's stdin contents as relayed by the outer parent.

        """
        return tests.tm.ok(
            tests.u.Cli.run(
                [sys.executable, "-c", _PARENT, _READER, mode],
                tests.m.Cli.RunRequest(input_data=_PAYLOAD),
            ).map(lambda output: output.stdout.strip()),
        )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_inherited_stdin_reaches_the_child() -> None:
        """The child reads exactly what the caller's stdin carries."""
        tests.tm.that(
            TestsFlextCliRuntimeInheritStdin._child_view("inherit"),
            eq=_PAYLOAD.strip(),
        )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_default_child_stdin_is_the_null_device() -> None:
        """Without the option the caller's stdin never reaches the child."""
        tests.tm.that(TestsFlextCliRuntimeInheritStdin._child_view("devnull"), eq="")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_child_exit_code_is_preserved_with_inherited_stdin() -> None:
        """The raw outcome keeps the child's exit code for the caller."""
        output = tests.tm.ok(
            tests.u.Cli.run(
                [sys.executable, "-c", "raise SystemExit(7)"],
                tests.m.Cli.RunRequest(
                    inherit_stdin=True,
                    check=False,
                    output=c.Cli.ProcessOutputMode.INHERIT,
                ),
            ),
        )

        tests.tm.that(output.exit_code, eq=7)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_run_failure_carries_the_typed_outcome() -> None:
        """A failed ``u.Cli.run`` carries the child's exit as data, not text."""
        failed = tests.u.Cli.run(
            [sys.executable, "-c", "raise SystemExit(7)"],
            tests.m.Cli.RunRequest(
                inherit_stdin=True, output=c.Cli.ProcessOutputMode.INHERIT
            ),
        )
        tests.tm.fail(failed, has="failed (7)")
        data = tests.tm.not_none(failed.error_data)
        tests.tm.that(data[c.Cli.PROCESS_EXIT_CODE_KEY], eq=7)
        tests.tm.that(data[c.Cli.PROCESS_TIMED_OUT_KEY], eq=False)
        tests.tm.that(data[c.Cli.PROCESS_FORWARDED_SIGNAL_KEY], eq=None)

    @staticmethod
    def test_inherit_stdin_and_input_data_are_one_source() -> None:
        """Declaring both stdin sources is rejected before any effect."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(tests.m.ValidationError):
            tests.m.Cli.ProcessOptions(inherit_stdin=True, input_data=_PAYLOAD)
