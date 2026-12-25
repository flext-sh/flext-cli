"""Table configuration and row normalization behind ``u.Cli.tables_*``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, MutableSequence, Sequence
from typing import TYPE_CHECKING

from flext_core import u
from typing_extensions import TypeForm

from flext_cli import c, m, p, r, t

if TYPE_CHECKING:
    from typing import ClassVar


class FlextCliUtilitiesTablesData:
    """Resolve the table configuration and normalize the rows of a table."""

    _TABLE_DATA_ADAPTER: ClassVar[t.ValueAdapter[t.Cli.TableDataSource]] = (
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
        settings: p.Cli.TableConfig | None = None,
        **settings_kwargs: t.Cli.TableConfigValue,
    ) -> p.Result[p.Cli.TableConfig]:
        """Resolve table config via canonical Pydantic model contract.

        An override the model rejects is the declared failure outcome and the
        result carries the ``ValidationError``; every other exception escapes.

        Returns:
            The resulting ``p.Result[p.Cli.TableConfig]``.

        """
        if settings is not None and not settings_kwargs:
            return r[p.Cli.TableConfig].ok(settings)
        base_data = (
            m.Cli.TableConfig.model_validate(settings).model_dump(
                exclude_computed_fields=True
            )
            if settings is not None
            else {}
        )
        settings_data = {**base_data, **settings_kwargs}
        try:
            resolved = m.Cli.TableConfig.model_validate(settings_data)
        except c.ValidationError as exc:
            return r[p.Cli.TableConfig].fail(
                c.Cli.OUTPUT_TABLE_CONFIG_INVALID_FMT.format(error=exc),
                exception=exc,
            )
        return r[p.Cli.TableConfig].ok(resolved)

    @staticmethod
    def tables_normalize_data(
        data: t.Cli.TableDataSource,
    ) -> p.Result[Sequence[t.Cli.TableRow]]:
        """Validate and normalize mapping/sequence inputs to tabulate rows.

        Returns:
            The resulting ``p.Result[Sequence[t.Cli.TableRow]]``.

        """
        try:
            validated_data = (
                FlextCliUtilitiesTablesData._TABLE_DATA_ADAPTER.validate_python(data)
            )
        except c.ValidationError as exc:
            return r[Sequence[t.Cli.TableRow]].fail(
                c.Cli.OUTPUT_TABLE_DATA_INVALID_FMT.format(error=exc),
                exception=exc,
            )

        if isinstance(validated_data, Mapping):
            return r[Sequence[t.Cli.TableRow]].ok([
                {"Key": key, "Value": u.normalize_to_json_value(value)}
                for key, value in validated_data.items()
            ])

        normalized_rows: MutableSequence[t.Cli.TableRow] = []
        for row in validated_data:
            if isinstance(row, Mapping):
                normalized_rows.append(
                    FlextCliUtilitiesTablesData._tables_normalize_mapping_row(row)
                )
                continue
            if not isinstance(row, str):
                normalized_rows.append(
                    FlextCliUtilitiesTablesData._tables_normalize_sequence_row(row)
                )
                continue
            return r[Sequence[t.Cli.TableRow]].fail(c.Cli.OUTPUT_TABLE_ROW_INVALID)

        return r[Sequence[t.Cli.TableRow]].ok(normalized_rows)


__all__: list[str] = ["FlextCliUtilitiesTablesData"]
