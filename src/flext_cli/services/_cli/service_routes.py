"""FLEXT CLI - Unified Typer abstraction service.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from functools import partial
from typing import TYPE_CHECKING

from flext_cli import m, p, u
from flext_cli.services._cli import FlextCliCliResultRoutes

if TYPE_CHECKING:
    from flext_cli import t


class FlextCliCliServiceRoutes(FlextCliCliResultRoutes):
    """Derives routes from service operations."""

    @classmethod
    def service_routes[R: p.Base](
        cls,
        service_type: type[p.Service[R]],
        *,
        provide: t.Cli.NullaryOperation[p.Service[R]],
        owner: type | None = None,
        names: tuple[str, ...] | None = None,
        operation_prefix: str = "",
        success_formatter: t.Cli.ServiceMessageFormatter | None = None,
        wrap: t.Cli.OperationWrapper | None = None,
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
            names: Operations to publish, by method name; all of them by default.
            operation_prefix: Shared API prefix omitted from command names.
            success_formatter: Optional output formatter receiving the operation name.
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
                success_formatter=(
                    cls._render_result_value
                    if success_formatter is None
                    else partial(success_formatter, operation.name)
                ),
            )
            for operation in u.service_operations(
                service_type, owner=owner, names=names
            )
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
