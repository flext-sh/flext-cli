"""Behavioral tests for ``cli.service_routes`` through a real Typer app.

Service operations become commands: the valid command renders its result,
rejected input exits non-zero with the validation cause, an input-less
operation runs without options, and ``--help`` never builds the service.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, override

import flext_infra
import pytest

import flext_cli
import tests
from tests import c, h, m, p, s, u

if TYPE_CHECKING:
    from tests import t


@flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("preserve_logging")
class TestsFlextCliServiceRoutes:
    """Behavioral contract of service-derived CLI routes."""

    class Greeter(s[p.Tests.ServiceStatus]):
        """Service whose public operations are the CLI.

        The service extends the tests sibling hierarchy, not
        ``FlextCliServiceBase``: ``cli.service_routes`` accepts any core
        ``FlextService`` subclass, so this keeps the contract honest for
        conforming services outside the CLI base.
        """

        greeting: str = "hello"
        ready: int = 1

        def greet_default(self) -> p.Result[p.Tests.ServiceStatus]:
            """Run the default service action.

            Returns:
                The resulting ``p.Result[p.Tests.ServiceStatus]``.

            """
            return self.report()

        @h.handler(command=m.Tests.ServiceGreeting)
        def greet_all(
            self,
            request: p.Tests.ServiceGreeting,
        ) -> p.Result[str]:
            """Greet someone by name.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return tests.r[str].ok(
                " ".join([f"{self.greeting} {request.name}"] * request.times)
            )

        @h.handler()
        def report(self) -> p.Result[p.Tests.ServiceStatus]:
            """Report the service status.

            Returns:
                The resulting ``p.Result[p.Tests.ServiceStatus]``.

            """
            return tests.r[p.Tests.ServiceStatus].ok(
                m.Tests.ServiceStatus(ready=self.ready),
            )

    class AlternateGreeter(Greeter):
        """A provider cannot replace the function selected by the route catalog."""

        @override
        @h.handler(command=m.Tests.ServiceGreeting)
        def greet_all(self, request: p.Tests.ServiceGreeting) -> p.Result[str]:
            """Expose a different implementation under the same method name.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return tests.r[str].ok(f"replacement {request.name}")

    @staticmethod
    def _app(
        provide: t.Cli.NullaryOperation[p.Service[p.Tests.ServiceStatus]],
    ) -> p.Cli.Application:
        app = flext_cli.cli.create_app_with_common_params(
            name="greeter", help_text="Greeter"
        )
        flext_cli.cli.register_result_routes(
            app,
            flext_cli.cli.service_routes(
                TestsFlextCliServiceRoutes.Greeter, provide=provide
            ),
        )
        return app

    @staticmethod
    def _unconfigured() -> p.Service[p.Tests.ServiceStatus]:
        msg = "adapter environment is not configured"
        raise RuntimeError(msg)

    def test_valid_command_renders_result_value(self) -> None:
        """A valid invocation exits zero and renders the operation value."""
        app = self._app(self.Greeter)

        outcome = tests.tm.ok(
            u.Tests.invoke_app(
                app, args=["greet-all", "--name", "ana", "--times", "2"]
            ),
        )

        tests.tm.ok(u.Cli.process_succeeded(outcome.outcome))
        tests.tm.that(outcome.stdout, has="hello ana hello ana")

    @pytest.mark.parametrize(
        "provider_available",
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                True, id="configured-provider"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                False, id="unavailable-provider-never-constructed"
            ),
        ],
    )
    def test_invalid_input_exits_with_usage_code_naming_the_option(
        self, *, provider_available: bool
    ) -> None:
        """Reject invalid input as a usage error before constructing a provider."""
        app = self._app(self.Greeter if provider_available else self._unconfigured)

        outcome = tests.tm.ok(
            u.Tests.invoke_app(
                app,
                args=[
                    "greet-all",
                    "--name",
                    "ana",
                    "--times",
                    c.ParserBooleanToken.ZERO,
                ],
            ),
        )

        tests.tm.fail(u.Cli.process_succeeded(outcome.outcome))
        tests.tm.that(outcome.stdout, eq="")
        tests.tm.that(outcome.outcome.raw_return_code, eq=c.Cli.EXIT_CODE_USAGE)
        tests.tm.that(outcome.stderr, has=["--times", "greater than or equal to 1"])
        tests.tm.that(outcome.stderr, lacks="Traceback")

    def test_input_less_operation_renders_json(self) -> None:
        """An operation without a request model runs with no options."""
        app = self._app(self.Greeter)

        outcome = tests.tm.ok(u.Tests.invoke_app(app, args=["report"]))

        tests.tm.ok(u.Cli.process_succeeded(outcome.outcome))
        tests.tm.that(outcome.stdout, has='{"ready":1}')

    @pytest.mark.parametrize(
        ("style", "expected"),
        [
            (None, "✅ hello ana\n"),
            (c.Cli.MessageTypes.SUCCESS, "✅ hello ana\n"),
            (c.Cli.MessageTypes.PLAIN, "hello ana\n"),
        ],
    )
    def test_route_style_decides_the_marker_of_the_value(
        self, style: c.Cli.MessageTypes | None, expected: str
    ) -> None:
        """Only a plain route prints the operation text without a marker."""
        app = flext_cli.cli.create_app_with_common_params(
            name="greeter", help_text="Greeter"
        )
        routes = flext_cli.cli.service_routes(self.Greeter, provide=self.Greeter)
        flext_cli.cli.register_result_routes(
            app,
            routes
            if style is None
            else flext_cli.cli.styled_routes(routes, success_type=style),
        )

        text = tests.tm.ok(u.Tests.invoke_app(app, args=["greet-all", "--name", "ana"]))
        payload = tests.tm.ok(u.Tests.invoke_app(app, args=["report"]))

        tests.tm.that(text.stdout, eq=expected)
        tests.tm.that(payload.stdout, eq='{"ready":1}\n')

    @staticmethod
    def test_result_route_declares_its_output_style() -> None:
        """The factory keeps the success style unless the caller names another."""

        def route(**style: c.Cli.MessageTypes) -> p.Cli.ResultCommandRoute:
            return flext_cli.cli.result_route(
                metadata=m.Cli.CommandMetadata(name="styled", help_text="Style."),
                model_cls=m.Tests.ServiceGreeting,
                handler=lambda request: tests.r[str].ok(request.name),
                success_formatter=str,
                **style,
            )

        tests.tm.that(route().success_type, eq=c.Cli.MessageTypes.SUCCESS)
        tests.tm.that(
            route(success_type=c.Cli.MessageTypes.PLAIN).success_type,
            eq=c.Cli.MessageTypes.PLAIN,
        )

    @staticmethod
    def _complete_route() -> m.Cli.ResultCommandRoute:
        def execute(_request: t.Cli.ModelLike) -> p.Result[str]:
            return tests.r[str].ok("done")

        return m.Cli.ResultCommandRoute(
            name="complete",
            help_text="Every field set.",
            model_cls=m.Tests.ServiceGreeting,
            handler=execute,
            success_message="finished",
            success_formatter=str,
        )

    def test_styled_routes_change_only_the_style(self) -> None:
        """Every other field keeps its value and the source route is untouched."""
        source = self._complete_route()
        before = dict(source)

        (styled,) = flext_cli.cli.styled_routes(
            (source,), success_type=c.Cli.MessageTypes.PLAIN
        )

        fields = m.Cli.ResultCommandRoute.model_fields
        tests.tm.that(dict(source), eq=before)
        tests.tm.that(
            {name: getattr(styled, name) for name in fields},
            eq=before | {"success_type": c.Cli.MessageTypes.PLAIN},
        )

    @pytest.mark.parametrize("style", ["unknown"])
    def test_styled_routes_reject_an_unknown_style(
        self, style: c.Cli.MessageTypes
    ) -> None:
        """The route model validates the style instead of keeping a wrong one."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            m.ValidationError, match="success_type"
        ):
            flext_cli.cli.styled_routes((self._complete_route(),), success_type=style)

    def test_execution_uses_catalogued_function_identity(self) -> None:
        """The provider supplies self, not a late replacement for the operation."""
        app = self._app(self.AlternateGreeter)
        outcome = tests.tm.ok(
            u.Tests.invoke_app(app, args=["greet-all", "--name", "ana"])
        )
        tests.tm.ok(u.Cli.process_succeeded(outcome.outcome))
        tests.tm.that(outcome.stdout, has="hello ana")
        tests.tm.ok("replacement" not in outcome.stdout)

    def test_inherited_family_uses_the_shared_operation_contract(self) -> None:
        """Family selection and CLI naming preserve the elected MRO callable."""
        app = flext_cli.cli.create_app_with_common_params(
            name="greeter", help_text="Greeter"
        )
        flext_cli.cli.register_result_routes(
            app,
            flext_cli.cli.service_routes(
                self.AlternateGreeter,
                provide=self.AlternateGreeter,
                owner=self.Greeter,
                operation_prefix="greet_",
            ),
        )

        outcome = tests.tm.ok(u.Tests.invoke_app(app, args=["all", "--name", "ana"]))

        tests.tm.ok(u.Cli.process_succeeded(outcome.outcome))
        expected = tests.tm.ok(
            self.AlternateGreeter().greet_all(m.Tests.ServiceGreeting(name="ana"))
        )
        tests.tm.that(outcome.stdout, has=expected)

    @staticmethod
    def test_result_route_preserves_validated_request_and_receipt_identity() -> None:
        """Only formatted text crosses the heterogeneous route boundary."""
        request = m.Tests.ServiceGreeting(name="ana")
        receipt = m.Tests.ServiceStatus(ready=1)
        requests: list[p.Tests.ServiceGreeting] = []
        receipts: list[p.Tests.ServiceStatus] = []

        def execute(value: p.Tests.ServiceGreeting) -> p.Result[p.Tests.ServiceStatus]:
            requests.append(value)
            return tests.r[p.Tests.ServiceStatus].ok(receipt)

        def render(value: p.Tests.ServiceStatus) -> str:
            receipts.append(value)
            return f"ready={value.ready}"

        route = flext_cli.cli.result_route(
            metadata=m.Cli.CommandMetadata(
                name="identity",
                help_text="Retain the typed request and receipt.",
            ),
            model_cls=m.Tests.ServiceGreeting,
            handler=execute,
            success_formatter=render,
        )
        result = route.handler(request)

        tests.tm.that(tests.tm.ok(result), eq=f"ready={receipt.ready}")
        tests.tm.ok(requests[0] is request)
        tests.tm.ok(receipts[0] is receipt)

    @staticmethod
    def test_result_route_retains_original_failure_metadata() -> None:
        """A failed typed operation reaches the public failure boundary intact."""
        request = m.Tests.ServiceGreeting(name="ana")
        cause = ValueError("operation rejected the input")
        failure = tests.r[p.Tests.ServiceStatus].fail(
            str(cause),
            error_code="operation-rejected",
            error_data={"name": request.name},
            exception=cause,
        )

        def execute(_value: p.Tests.ServiceGreeting) -> p.Result[p.Tests.ServiceStatus]:
            return failure

        def render(_value: p.Tests.ServiceStatus) -> str:
            message = "a failed operation must not format a receipt"
            raise AssertionError(message)

        route = flext_cli.cli.result_route(
            metadata=m.Cli.CommandMetadata(
                name="rejected",
                help_text="Preserve the operation failure.",
            ),
            model_cls=m.Tests.ServiceGreeting,
            handler=execute,
            success_formatter=render,
        )
        result = route.handler(request)

        tests.tm.fail(result)
        tests.tm.that(result.error, eq=failure.error)
        tests.tm.that(result.error_code, eq=failure.error_code)
        tests.tm.that(result.error_data, eq=failure.error_data)
        tests.tm.ok(result.exception is cause)

    @staticmethod
    @pytest.mark.parametrize("origin", ["handler", "formatter"])
    def test_result_route_leaves_native_exceptions_unchanged(origin: str) -> None:
        """Neither execution nor output formatting normalizes the first cause."""
        cause = ValueError(f"{origin} rejected execution")

        def execute(_value: p.Tests.ServiceGreeting) -> p.Result[p.Tests.ServiceStatus]:
            if origin == "handler":
                raise cause
            return tests.r[p.Tests.ServiceStatus].ok(m.Tests.ServiceStatus(ready=1))

        def render(_value: p.Tests.ServiceStatus) -> str:
            raise cause

        route = flext_cli.cli.result_route(
            metadata=m.Cli.CommandMetadata(
                name="native-error",
                help_text="Leave the first exception unchanged.",
            ),
            model_cls=m.Tests.ServiceGreeting,
            handler=execute,
            success_formatter=render,
        )

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match=f"^{origin} rejected execution$"
        ) as captured:
            route.handler(m.Tests.ServiceGreeting(name="ana"))

        tests.tm.ok(captured.value is cause)

    @pytest.mark.parametrize(
        "args",
        [["--help"], ["greet-all", "--help"], ["report", "--help"]],
    )
    def test_help_builds_no_adapter(self, args: list[str]) -> None:
        """Help renders from the class; the unconfigured provider never runs."""
        app = self._app(self._unconfigured)

        outcome = tests.tm.ok(u.Tests.invoke_app(app, args=args))

        tests.tm.ok(u.Cli.process_succeeded(outcome.outcome))
        tests.tm.that(outcome.stdout, has="Usage")

    def test_execution_reaches_the_provider(self) -> None:
        """Executing a command builds the service through the provider."""
        app = self._app(self._unconfigured)

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            RuntimeError, match="not configured"
        ):
            flext_cli.cli.execute_app(app, prog_name="greeter", args=["report"])

    @staticmethod
    def test_required_excluded_request_field_fails_at_build() -> None:
        """A required field that no option can supply is a build-time defect."""

        class Hidden(m.BaseModel):
            token: str = m.Field(exclude=True)

        with flext_infra.FlextInfraTestRunner.nodes.raises(TypeError, match="token"):
            flext_cli.cli.model_command(Hidden, lambda _params: True)
