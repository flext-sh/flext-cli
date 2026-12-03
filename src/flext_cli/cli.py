"""CLI entrypoint for flext-cli — executes the project API handlers.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence

from flext_cli import api, m
from flext_cli.report import report_command


def main(args: Sequence[str] | None = None) -> int:
    """Execute the API-declared handlers through the adapter framework.

    Declared routes register through the API service; with none declared the
    framework owns help and argument errors, so this entry never reports an
    empty success.

    Args:
        args: Optional command-line tokens passed to the application.

    Returns:
        The resulting exit code.

    """
    application = api.cli.create_app_with_common_params(
        name="flext-cli",
        help_text="FLEXT developer CLI and SSOT for CLI-adjacent domains.",
    )
    api.cli.register_result_command(
        application,
        route=api.cli.result_route(
            metadata=m.Cli.CommandMetadata(
                name="report",
                help_text="Render a unified FLEXT report (JSON payload in, Markdown"
                " or JSON out).",
            ),
            model_cls=m.Cli.ReportRequest,
            handler=report_command,
            success_formatter=lambda _value: "",
        ),
    )
    executed = api.cli.execute_app(
        application,
        prog_name="flext-cli",
        args=args,
    )
    return api.cli.finalize_result(executed)


def __getattr__(name: str) -> object:
    """Delegate attribute access to the FlextCli facade instance.

    Returns:
        The resulting ``object``.

    Raises:
        AttributeError: If ``name.startswith(('_', 'model_'))``.

    """
    if name.startswith(("_", "model_")):
        raise AttributeError(name)
    return getattr(api.cli, name)


def __dir__() -> list[str]:
    """Include facade attributes in directory listing.

    Returns:
        The resulting ``list[str]``.

    """
    return sorted({*dir(api.cli), "main"})


__all__: list[str] = ["main"]
