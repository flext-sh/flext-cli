"""CLI entrypoint for flext-cli — executes the project API handlers.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_cli import FlextCli, m, report_command

if TYPE_CHECKING:
    from collections.abc import Sequence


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
    cli = FlextCli.fetch_global()
    application = cli.create_app_with_common_params(
        name="flext-cli",
        help_text="FLEXT developer CLI and SSOT for CLI-adjacent domains.",
    )
    cli.register_command(
        application,
        name="report",
        help_text="Render a unified FLEXT data report (JSON payload in, table out).",
        command=report_command,
    )
    executed = cli.execute_app(
        application,
        prog_name="flext-cli",
        args=args,
    )
    return cli.finalize_result(executed)


def __getattr__(name: str) -> object:
    """Delegate attribute access to the FlextCli facade instance.

    Returns:
        The resulting ``object``.

    Raises:
        AttributeError: For private or Pydantic model attributes.

    """
    if name.startswith("_") or name in dir(m.BaseModel):
        raise AttributeError(name)
    return getattr(FlextCli.fetch_global(), name)


def __dir__() -> list[str]:
    """Include facade attributes in directory listing.

    Returns:
        The resulting ``list[str]``.

    """
    return sorted({*dir(FlextCli.fetch_global()), "main"})


__all__: list[str] = ["main"]
