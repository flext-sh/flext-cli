"""Common utilities for FLEXT CLI examples.

Eliminates code duplication across example files by providing shared patterns
and common functionality using ONLY cli wrappers - NO direct Rich imports!
All data transport uses Pydantic v2 models from flext_cli (m.Cli).

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import Mapping, MutableSequence
from typing import TYPE_CHECKING

import flext_cli
from examples import c, m
from flext_cli import FlextCliUtilities

if TYPE_CHECKING:
    from collections.abc import Sequence

    from examples import p, t


class ExamplesFlextCliUtilities(FlextCliUtilities):
    """Public examples utility facade extending flext-cli utilities."""

    @staticmethod
    def to_json_dict(data: t.JsonMapping) -> p.Cli.DisplayData:
        """Wrap a JSON mapping in DisplayData for the table renderers.

        Returns:
            The resulting ``m.Cli.DisplayData``.

        """
        return m.Cli.DisplayData(data=data)

    @staticmethod
    def print_demo_completion(
        demo_name: str,
        features: Sequence[str],
        *,
        style: c.Cli.MessageStyles = c.Cli.MessageStyles.GREEN,
        bold_style: c.Cli.MessageStyles = c.Cli.MessageStyles.BOLD_GREEN,
    ) -> None:
        """Print standardized demo completion message using cli."""
        flext_cli.cli.print(f"\n🎉 {demo_name} Complete", style=bold_style)
        flext_cli.cli.print(f"✅ {demo_name} Completed!", style=style)
        flext_cli.cli.print(
            "\nKey Features Demonstrated:", style=c.Cli.MessageStyles.CYAN
        )
        for feature in features:
            flext_cli.cli.print(f"  • {feature}", style=c.Cli.MessageStyles.WHITE)
        flext_cli.cli.print(
            "\nAll operations used r pattern for error handling!",
            style=c.Cli.MessageStyles.YELLOW,
        )

    @staticmethod
    def display_config_table(
        config_data: p.Cli.DisplayData | m.Value,
        headers: Sequence[str] | None = None,
    ) -> None:
        """Display configuration as a table using canonical example models."""
        if headers is None:
            headers = ["Setting", "Value"]
        rows: MutableSequence[Mapping[str, str]] = []
        if isinstance(config_data, m.Cli.DisplayData):
            for key, value in config_data.data.items():
                rows.append({"Setting": key, "Value": str(value)})
        else:
            dumped = config_data.model_dump(mode="json")
            for key, value in dumped.items():
                rows.append({"Setting": key, "Value": str(value)})
        flext_cli.cli.show_table(rows, headers=headers)

    @staticmethod
    def display_success_summary(
        operation: str,
        details: p.Cli.SuccessSummaryDetails | None = None,
    ) -> None:
        """Display a standardized success summary using cli."""
        flext_cli.cli.print(
            f"✅ {operation} completed successfully!",
            style=c.Cli.MessageStyles.BOLD_GREEN,
        )
        if details is not None:
            for key, value in details.root.items():
                flext_cli.cli.print(
                    f"   {key}: {value}", style=c.Cli.MessageStyles.CYAN
                )


u = ExamplesFlextCliUtilities

__all__: MutableSequence[str] = ["ExamplesFlextCliUtilities", "u"]
