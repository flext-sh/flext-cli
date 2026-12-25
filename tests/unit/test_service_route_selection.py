"""Behavioral tests for the operations ``cli.operation_routes`` publishes and wraps.

The consumer selects what reaches the command line; ``wrap`` puts one consumer step
around every operation without rebuilding its route.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_infra import FlextInfraTestRunner

from flext_cli import cli
from tests import h, m, p, r, s, tm, u

if TYPE_CHECKING:
    from tests import t


@FlextInfraTestRunner.nodes.mark.usefixtures("preserve_logging")
class TestsFlextCliServiceRouteSelection:
    """Contract of the selection and of the wrapper."""

    class Greeter(s[str]):
        """Service with one operation of each kind."""

        greeting: str = "hello"

        @h.handler(command=m.Tests.ServiceGreeting)
        def greet(self, request: p.Tests.ServiceGreeting) -> p.Result[str]:
            """Greet someone by name.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return r[str].ok(f"{self.greeting} {request.name}")

        @h.query()
        def show(self) -> p.Result[str]:
            """Show the greeting.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return r[str].ok(self.greeting)

    def test_only_the_named_operations_become_routes(self) -> None:
        """An operation left out of the selection is not a command."""
        _greet, show = u.service_operations(self.Greeter)
        routes = cli.operation_routes((show,), provide=self.Greeter)

        tm.that([route.name for route in routes], eq=["show"])

    def test_wrap_runs_around_every_operation(self) -> None:
        """The wrapper sees the operation and the request, and the result returns."""
        seen: list[tuple[str, str]] = []

        def audited(
            operation: p.ServiceOperation, run: t.Cli.OperationRunner
        ) -> t.Cli.OperationRunner:
            def execute(request: t.BaseModelType) -> p.Result[t.JsonPayload]:
                seen.append((operation.name, operation.kind))
                return run(request)

            return execute

        app = cli.create_app_with_common_params(name="greeter", help_text="Greeter")
        cli.register_result_routes(
            app,
            cli.operation_routes(
                u.service_operations(self.Greeter), provide=self.Greeter, wrap=audited
            ),
        )

        greeted = tm.ok(u.Tests.invoke_app(app, args=["greet", "--name", "ana"]))
        shown = tm.ok(u.Tests.invoke_app(app, args=["show"]))

        tm.that(greeted.stdout, has="hello ana")
        tm.that(shown.stdout, has="hello")
        tm.that(seen, eq=[("greet", "command"), ("show", "query")])

    def test_wrap_can_refuse_before_the_service_is_built(self) -> None:
        """A failed precondition reaches the user and builds no service."""

        def unavailable() -> p.Service[str]:
            message = "the service must not be built"
            raise AssertionError(message)

        def refused(
            _operation: p.ServiceOperation, _run: t.Cli.OperationRunner
        ) -> t.Cli.OperationRunner:
            return lambda _request: r[str].fail("registry is missing")

        app = cli.create_app_with_common_params(name="greeter", help_text="Greeter")
        cli.register_result_routes(
            app,
            cli.operation_routes(
                u.service_operations(self.Greeter), provide=unavailable, wrap=refused
            ),
        )

        outcome = tm.ok(u.Tests.invoke_app(app, args=["show"]))

        tm.fail(u.Cli.process_succeeded(outcome.outcome))
        tm.that(outcome.stdout + outcome.stderr, has="registry is missing")

    def test_an_exception_of_the_formatter_escapes(self) -> None:
        """A defect of the consumer's text is not a failure of the operation."""

        def broken(_name: str, _value: t.Cli.ResultValue) -> str:
            message = "formatter defect"
            raise KeyError(message)

        _greet, show = cli.service_routes(
            self.Greeter, provide=self.Greeter, success_formatter=broken
        )

        with FlextInfraTestRunner.nodes.raises(KeyError, match="formatter defect"):
            show.handler(m.Cli.EmptyRequest())


__all__: list[str] = ["TestsFlextCliServiceRouteSelection"]
