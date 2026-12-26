"""FLEXT CLI - Unified Typer abstraction service.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from functools import partial

from flext_cli import m, p, r, t, u
from flext_cli.services._cli import FlextCliCliResultRoutes


class FlextCliCliServiceRoutes(FlextCliCliResultRoutes):
    """Derives routes from service operations."""

    @classmethod
    def service_routes[R: p.Base](
        cls,
        service_type: type[p.Service[R]],
        *,
        provide: t.Cli.NullaryOperation[p.Service[R]],
        owner: type | None = None,
        operation_prefix: str = "",
        success_formatter: t.Cli.ServiceMessageFormatter | None = None,
    ) -> tuple[p.Cli.ResultCommandRoute, ...]:
        """Derive one result route per operation of a core service class.

        Routes come from ``u.service_operations(service_type)``: the kebab-case
        operation name, its summary as help, and its request model or the
        shared ``m.Cli.EmptyRequest``. ``provide`` builds the service only when
        a command executes, so ``--help`` constructs no adapter. A successful
        result value is rendered; rejected input renders its cause on stderr
        and exits non-zero with the ``ValidationError`` as the failure cause.
        Any ``FlextService`` subclass conforms, including sibling service
        hierarchies that share the core contract without the CLI base.

        Routes keep the ``SUCCESS`` style. An operation whose text reports a
        state, not a success, renders it unchanged when its route passes
        through ``cli.styled_routes`` with
        ``success_type=c.Cli.MessageTypes.PLAIN``.

        Args:
            service_type: Core service class whose operations become routes.
            provide: Callable building the service instance at execution time.
            owner: Inherited operation family, or the complete service by default.
            operation_prefix: Shared API prefix omitted from command names.
            success_formatter: Optional output formatter receiving the operation name.

        Returns:
            The resulting ``tuple[p.Cli.ResultCommandRoute, ...]``.

        """
        return cls.operation_routes(
            u.service_operations(service_type, owner=owner),
            provide=provide,
            operation_prefix=operation_prefix,
            wrap=(
                None
                if success_formatter is None
                else partial(cls._formatted, success_formatter)
            ),
        )

    @classmethod
    def operation_routes[R: p.Base](
        cls,
        operations: tuple[p.ServiceOperation, ...],
        *,
        provide: t.Cli.NullaryOperation[p.Service[R]],
        operation_prefix: str = "",
        wrap: t.Cli.OperationWrapper | None = None,
    ) -> tuple[p.Cli.ResultCommandRoute, ...]:
        """Derive one result route per operation a consumer selected.

        The consumer selects them from ``u.service_operations``; an operation
        left out is not a command (ADR-041 Decision 2).

        Args:
            operations: Catalogued operations to publish.
            provide: Callable building the service instance at execution time.
            operation_prefix: Shared API prefix omitted from command names.
            wrap: Optional step around every operation, such as an audit or a
                precondition. It receives the operation and its runner and
                returns the runner the route calls.

        Returns:
            The resulting ``tuple[p.Cli.ResultCommandRoute, ...]``.

        """
        around = wrap or cls._unwrapped
        return tuple(
            cls.result_route(
                metadata=m.Cli.CommandMetadata(
                    name=(
                        operation.name.removeprefix(operation_prefix).replace("_", "-")
                    ),
                    help_text=operation.summary,
                ),
                model_cls=operation.request or m.Cli.EmptyRequest,
                handler=around(
                    operation, partial(u.invoke_operation, operation, provide)
                ),
                success_formatter=cls._render_result_value,
            )
            for operation in operations
        )

    @staticmethod
    def _unwrapped(
        _operation: p.ServiceOperation, run: t.Cli.OperationRunner
    ) -> t.Cli.OperationRunner:
        """Run the operation with no step around it.

        Returns:
            The runner itself.

        """
        return run

    @staticmethod
    def _formatted(
        formatter: t.Cli.ServiceMessageFormatter,
        operation: p.ServiceOperation,
        run: t.Cli.OperationRunner,
    ) -> t.Cli.OperationRunner:
        """Turn the value of the operation into the consumer's own text.

        The operation already ran, so an exception of the formatter escapes
        instead of becoming a failure of the operation.

        Returns:
            The runner whose successful value is that text.

        """

        def execute(request: t.BaseModelType) -> p.Result[t.JsonPayload]:
            result = run(request)
            if result.failure:
                return result
            return r[t.JsonPayload].ok(formatter(operation.name, result.value))

        return execute

    @staticmethod
    def _render_result_value(value: t.Cli.ResultValue) -> str:
        """Render a successful operation value as text or JSON.

        Returns:
            The resulting ``str``.

        """
        normalized = u.normalize_to_json_value(value)
        if isinstance(normalized, str):
            return normalized
        return u.to_json(normalized).decode()


__all__: list[str] = ["FlextCliCliServiceRoutes"]
