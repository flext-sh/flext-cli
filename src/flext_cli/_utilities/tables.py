"""CLI table data helpers shared through ``u.Cli``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, MutableSequence, Sequence
from typing import TYPE_CHECKING

from flext_core import r, u
from typing_extensions import TypeForm

import flext_cli
from flext_cli import t
from flext_cli._utilities import _tables

if TYPE_CHECKING:
    from typing import ClassVar


class FlextCliUtilitiesTables:
    """Table helpers exposed through ``u.Cli.tables_*``."""

    TABLE_DATA_ADAPTER: ClassVar[t.ValueAdapter[t.Cli.TableDataSource]] = (
        u.type_adapter(TypeForm(t.Cli.TableDataSource))
    )

    @staticmethod
    def _tables_normalize_mapping_row(
        row: t.Cli.TableMappingRow,
    ) -> t.Cli.TableMappingRow:
        """Normalize one mapping row to JSON-compatible values.

        Returns:
            The resulting ``t.Cli.TableMappingRow``.

        """
        return {key: u.normalize_to_json_value(value) for key, value in row.items()}

    @staticmethod
    def _tables_normalize_sequence_row(
        row: t.Cli.TableSequenceRow,
    ) -> t.Cli.TableSequenceRow:
        """Normalize one sequence row to JSON-compatible values.

        Returns:
            The resulting ``t.Cli.TableSequenceRow``.

        """
        return [u.normalize_to_json_value(value) for value in row]

    @staticmethod
    def tables_resolve_config(
        settings: flext_cli.p.Cli.TableConfig | None = None,
        **settings_kwargs: t.Cli.TableConfigValue,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.TableConfig]:
        """Resolve table config via canonical Pydantic model contract.

        An override the model rejects is the declared failure outcome and the
        result carries the ``ValidationError``; every other exception escapes.

        Returns:
            The resulting ``p.Result[p.Cli.TableConfig]``.

        """
        if settings is not None and not settings_kwargs:
            return r[flext_cli.p.Cli.TableConfig].ok(settings)
        base_data = (
            flext_cli.m.Cli.TableConfig.model_validate(settings).model_dump(
                exclude_computed_fields=True
            )
            if settings is not None
            else {}
        )
        settings_data = {**base_data, **settings_kwargs}
        try:
            resolved = flext_cli.m.Cli.TableConfig.model_validate(settings_data)
        except flext_cli.c.ValidationError as exc:
            return r[flext_cli.p.Cli.TableConfig].fail(
                flext_cli.c.Cli.OUTPUT_TABLE_CONFIG_INVALID_FMT.format(error=exc),
                exception=exc,
            )
        return r[flext_cli.p.Cli.TableConfig].ok(resolved)

    @staticmethod
    def tables_normalize_data(
        data: t.Cli.TableDataSource,
    ) -> flext_cli.p.Result[Sequence[t.Cli.TableRow]]:
        """Validate and normalize mapping/sequence inputs to tabulate rows.

        Returns:
            The resulting ``p.Result[Sequence[t.Cli.TableRow]]``.

        """
        try:
            validated_data = FlextCliUtilitiesTables.TABLE_DATA_ADAPTER.validate_python(
                data,
            )
        except flext_cli.c.ValidationError as exc:
            return r[Sequence[t.Cli.TableRow]].fail(
                flext_cli.c.Cli.OUTPUT_TABLE_DATA_INVALID_FMT.format(error=exc),
                exception=exc,
            )

        if isinstance(validated_data, Mapping):
            validated_mapping = validated_data
            return r[Sequence[t.Cli.TableRow]].ok([
                {"Key": key, "Value": u.normalize_to_json_value(value)}
                for key, value in validated_mapping.items()
            ])

        normalized_rows: MutableSequence[t.Cli.TableRow] = []
        for row in validated_data:
            if isinstance(row, Mapping):
                normalized_rows.append(
                    FlextCliUtilitiesTables._tables_normalize_mapping_row(row),
                )
                continue
            if not isinstance(row, str):
                normalized_rows.append(
                    FlextCliUtilitiesTables._tables_normalize_sequence_row(row),
                )
                continue
            return r[Sequence[t.Cli.TableRow]].fail(
                flext_cli.c.Cli.OUTPUT_TABLE_ROW_INVALID
            )

        return r[Sequence[t.Cli.TableRow]].ok(normalized_rows)

    @staticmethod
    def tables_render(
        rows: Sequence[t.Cli.TableRow],
        settings: flext_cli.p.Cli.TableConfig,
    ) -> flext_cli.p.Result[str]:
        """Render normalized rows to a plain-text table string.

        Returns:
            The resulting ``p.Result[str]``.

        """
        headers: str | Sequence[str]
        if not settings.show_header:
            # NOTE (multi-agent): Empty headers use the immutable sequence contract.
            headers = ()
        elif isinstance(settings.headers, str):
            headers = settings.headers
        else:
            headers = tuple(settings.headers)

        colalign = settings.colalign
        if isinstance(headers, str):
            if not rows:
                column_count = 0
            elif isinstance(rows[0], Mapping):
                column_count = len(rows[0])
            else:
                column_count = len(rows[0])
        else:
            column_count = len(headers)

        if colalign is not None and column_count > 0 and len(colalign) > column_count:
            colalign = colalign[:column_count]

        rendered_table = _tables.FlextCliUtilitiesTablesRenderer.render(
            rows,
            flext_cli.m.Cli.TableColumnPolicy(
                headers=headers, colalign=tuple(colalign or ())
            ),
            settings,
        )
        return r[str].ok(rendered_table)


__all__: MutableSequence[str] = ["FlextCliUtilitiesTables"]
