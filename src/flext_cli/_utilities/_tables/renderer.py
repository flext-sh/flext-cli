"""Plain-text table rendering engine for the CLI tables facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, MutableSequence, Sequence
from functools import cache
from typing import TYPE_CHECKING

from flext_core import u
from typing_extensions import TypeForm

from flext_cli import c, e, m, p, r, t

if TYPE_CHECKING:
    from collections.abc import Callable
    from typing import ClassVar


class FlextCliUtilitiesTablesRenderer:
    """Render normalized table rows to deterministic plain-text tables."""

    _EMPTY: ClassVar[str] = ""
    _GAP: ClassVar[str] = "  "
    _TSV_GAP: ClassVar[str] = "\t"
    _ROW_GLYPH: ClassVar[str] = "-"
    _ROW_EDGE: ClassVar[str] = "+"
    _COLUMN_EDGE: ClassVar[str] = "|"
    _INDEX_HEADER: ClassVar[str] = ""
    _PAD_METHODS: ClassVar[Mapping[str, Callable[[str, int], str]]] = {
        "left": str.ljust,
        "right": str.rjust,
        "center": str.center,
    }
    _DECIMAL_ALIASES: ClassVar[frozenset[str]] = frozenset({"decimal", "right"})
    _SHAPES: ClassVar[Mapping[str, str]] = {
        c.Cli.TabularFormat.PLAIN: "plain",
        c.Cli.TabularFormat.TSV: "tsv",
        c.Cli.TabularFormat.GRID: "grid",
        c.Cli.TabularFormat.FANCY_GRID: "grid",
        c.Cli.TabularFormat.PIPE: "pipe",
        c.Cli.TabularFormat.RST: "rst",
    }
    _SHAPE_SIMPLE: ClassVar[str] = "simple"
    _RST_GLYPH: ClassVar[str] = "="

    @staticmethod
    def _format_cell(value: t.JsonPayload, floatfmt: str, missingval: str) -> str:
        if value is None:
            return missingval
        if isinstance(value, float):
            return format(value, floatfmt)
        return str(value)

    @staticmethod
    def _pad(cell: str, width: int, alignment: str) -> str:
        return FlextCliUtilitiesTablesRenderer._PAD_METHODS.get(alignment, str.ljust)(
            cell, width
        )

    @staticmethod
    def _is_numeric(cell: str) -> bool:
        try:
            float(cell)
        except ValueError:
            is_numeric_cell = False
        else:
            is_numeric_cell = True
        return is_numeric_cell

    @classmethod
    def _header_labels(
        cls,
        rows: Sequence[t.Cli.TableRow],
        headers: str | Sequence[str],
    ) -> list[str]:
        if headers == "firstrow" and rows:
            return [str(cell) for cell in rows[0]]
        if headers == "keys" and rows and isinstance(rows[0], Mapping):
            return list(rows[0])
        if isinstance(headers, str):
            return []
        return list(headers)

    @staticmethod
    def _column_alignment(
        index: int,
        numeric_columns: set[int],
        colalign: Sequence[str],
        settings: p.Cli.TableConfig,
    ) -> str:
        """Resolve the padding alignment of one column.

        Returns:
            The explicit override, the numeric or text default, or ``left``.

        """
        override = (
            colalign[index]
            if index < len(colalign)
            else FlextCliUtilitiesTablesRenderer._EMPTY
        )
        if override:
            requested = override
        elif index in numeric_columns:
            requested = settings.numalign
        else:
            return (
                settings.stralign
                if settings.stralign in FlextCliUtilitiesTablesRenderer._PAD_METHODS
                else "left"
            )
        resolved = (
            "right"
            if requested in FlextCliUtilitiesTablesRenderer._DECIMAL_ALIASES
            else requested
        )
        return (
            resolved
            if resolved in FlextCliUtilitiesTablesRenderer._PAD_METHODS
            else "left"
        )

    @classmethod
    def _row_values(cls, row: t.Cli.TableRow) -> list[t.JsonPayload]:
        if isinstance(row, Mapping):
            return list(row.values())
        return list(row)

    @classmethod
    def _prepare_cells(
        cls,
        data_rows: Sequence[t.Cli.TableRow],
        column_count: int,
        *,
        settings: p.Cli.TableConfig,
    ) -> list[list[str]]:
        return [
            [
                cls._format_cell(value, settings.floatfmt, settings.missingval)
                for value in (
                    cls._row_values(row)
                    + [None] * (column_count - len(cls._row_values(row)))
                )[:column_count]
            ]
            for row in data_rows
        ]

    @classmethod
    def _numeric_columns(
        cls,
        cells: Sequence[Sequence[str]],
        *,
        settings: p.Cli.TableConfig,
    ) -> set[int]:
        if settings.disable_numparse is True or not cells:
            return set()
        skipped: set[int] = (
            set(settings.disable_numparse)
            if isinstance(settings.disable_numparse, list)
            else set()
        )
        return {
            index
            for index in range(len(cells[0]))
            if index not in skipped
            and all(
                (row[index] == settings.missingval) or cls._is_numeric(row[index])
                for row in cells
            )
        }

    @classmethod
    def _render(
        cls,
        rows: Sequence[t.Cli.TableRow],
        policy: p.Cli.TableColumnPolicy,
        settings: p.Cli.TableConfig,
    ) -> str:
        """Render normalized rows with the configured tabular format shape.

        Returns:
            The resulting ``str``.

        """
        header_labels = cls._header_labels(rows, policy.headers)
        data_rows = rows[1:] if policy.headers == "firstrow" and rows else rows
        indexed_labels, indexed_rows = cls._apply_index(data_rows, settings)
        if indexed_labels is not None:
            header_labels = [*indexed_labels, *header_labels]
            data_rows = indexed_rows
        column_count = max(
            [len(header_labels), *(len(row) for row in data_rows)],
            default=0,
        )
        cells = cls._prepare_cells(data_rows, column_count, settings=settings)
        numeric_columns = cls._numeric_columns(cells, settings=settings)
        return cls._compose(
            m.Cli.TableLayout(
                cells=tuple(tuple(row) for row in cells),
                header_labels=tuple(header_labels),
                widths=tuple(
                    max([
                        len(header_labels[index]) if index < len(header_labels) else 0,
                        *(len(row[index]) for row in cells),
                    ])
                    for index in range(column_count)
                ),
                alignments=tuple(
                    cls._column_alignment(
                        index, numeric_columns, policy.colalign, settings
                    )
                    for index in range(column_count)
                ),
            ),
            settings=settings,
        )

    @staticmethod
    def _apply_index(
        data_rows: Sequence[t.Cli.TableRow],
        settings: p.Cli.TableConfig,
    ) -> tuple[list[str] | None, Sequence[t.Cli.TableRow]]:
        if settings.showindex is True:
            return (
                [FlextCliUtilitiesTablesRenderer._INDEX_HEADER],
                [[str(number + 1), *row] for number, row in enumerate(data_rows)],
            )
        if isinstance(settings.showindex, list):
            return (
                [str(value) for value in settings.showindex],
                [
                    [str(settings.showindex[number]), *row]
                    for number, row in enumerate(data_rows)
                ],
            )
        return None, data_rows

    @classmethod
    def _compose_pipe(
        cls,
        layout: p.Cli.TableLayout,
        *,
        settings: p.Cli.TableConfig,
    ) -> str:
        """Compose the header, separator, and rows of a pipe table.

        Returns:
            The rendered pipe table.

        """
        cells, header_labels = layout.cells, layout.header_labels
        widths, alignments = layout.widths, layout.alignments
        lines: list[str] = []
        if header_labels and settings.show_header:
            lines.extend([
                FlextCliUtilitiesTablesRenderer._COLUMN_EDGE
                + FlextCliUtilitiesTablesRenderer._COLUMN_EDGE.join(
                    f" {cls._pad(label, widths[index], alignments[index])} "
                    for index, label in enumerate(header_labels)
                )
                + FlextCliUtilitiesTablesRenderer._COLUMN_EDGE,
                FlextCliUtilitiesTablesRenderer._COLUMN_EDGE
                + FlextCliUtilitiesTablesRenderer._COLUMN_EDGE.join(
                    f" {FlextCliUtilitiesTablesRenderer._ROW_GLYPH * width} "
                    for width in widths
                )
                + FlextCliUtilitiesTablesRenderer._COLUMN_EDGE,
            ])
        lines.extend(
            FlextCliUtilitiesTablesRenderer._COLUMN_EDGE
            + FlextCliUtilitiesTablesRenderer._COLUMN_EDGE.join(
                f" {cls._pad(cell, widths[index], alignments[index])} "
                for index, cell in enumerate(row)
            )
            + FlextCliUtilitiesTablesRenderer._COLUMN_EDGE
            for row in cells
        )
        return "\n".join(lines)

    @staticmethod
    def _compose_tsv(
        cells: Sequence[Sequence[str]],
        header_labels: Sequence[str],
        *,
        settings: p.Cli.TableConfig,
    ) -> str:
        """Compose an unpadded tab-separated header and rows.

        Returns:
            The rendered tab-separated table.

        """
        lines: list[str] = []
        if header_labels and settings.show_header:
            lines.append(FlextCliUtilitiesTablesRenderer._TSV_GAP.join(header_labels))
        lines.extend(
            FlextCliUtilitiesTablesRenderer._TSV_GAP.join(row) for row in cells
        )
        return "\n".join(lines)

    @classmethod
    def _compose(
        cls,
        layout: p.Cli.TableLayout,
        *,
        settings: p.Cli.TableConfig,
    ) -> str:
        shape = FlextCliUtilitiesTablesRenderer._SHAPES.get(
            settings.table_format, FlextCliUtilitiesTablesRenderer._SHAPE_SIMPLE
        )
        if shape == "pipe":
            return cls._compose_pipe(layout, settings=settings)
        if shape == "tsv":
            return cls._compose_tsv(
                layout.cells, layout.header_labels, settings=settings
            )
        cells, header_labels = layout.cells, layout.header_labels
        widths, alignments = layout.widths, layout.alignments
        lines: list[str] = []
        border = (
            FlextCliUtilitiesTablesRenderer._ROW_EDGE
            + FlextCliUtilitiesTablesRenderer._ROW_EDGE.join(
                FlextCliUtilitiesTablesRenderer._ROW_GLYPH * (width + 2)
                for width in widths
            )
            + FlextCliUtilitiesTablesRenderer._ROW_EDGE
        )
        rst_rule = FlextCliUtilitiesTablesRenderer._RST_GLYPH * (
            sum(widths) + 2 * (len(widths) - 1)
        )
        if shape == "grid":
            lines.append(border)
        if header_labels and settings.show_header:
            lines.append(
                FlextCliUtilitiesTablesRenderer._GAP.join(
                    cls._pad(label, widths[index], alignments[index])
                    for index, label in enumerate(header_labels)
                ),
            )
            if shape == "simple":
                lines.append(
                    FlextCliUtilitiesTablesRenderer._GAP.join(
                        FlextCliUtilitiesTablesRenderer._ROW_GLYPH * width
                        for width in widths
                    )
                )
            elif shape == "grid":
                lines.append(border)
            elif shape == "rst":
                lines.append(rst_rule)
        lines.extend(
            FlextCliUtilitiesTablesRenderer._GAP.join(
                cls._pad(cell, widths[index], alignments[index])
                for index, cell in enumerate(row)
            )
            for row in cells
        )
        if shape == "grid":
            lines.append(border)
        elif shape == "rst":
            lines.append(rst_rule)
        return "\n".join(lines)

    @staticmethod
    @cache
    def _tables_data_adapter() -> t.ValueAdapter[t.Cli.TableDataSource]:
        """Build the input adapter when a table is first validated.

        Returns:
            The cached validator for table inputs.

        """
        return u.type_adapter(TypeForm(t.Cli.TableDataSource))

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
                c.Cli.OUTPUT_TABLE_CONFIG_INVALID_FMT.format(error=e.error_text(exc)),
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
                FlextCliUtilitiesTablesRenderer._tables_data_adapter().validate_python(
                    data,
                )
            )
        except c.ValidationError as exc:
            return r[Sequence[t.Cli.TableRow]].fail(
                c.Cli.OUTPUT_TABLE_DATA_INVALID_FMT.format(error=e.error_text(exc)),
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
                    FlextCliUtilitiesTablesRenderer._tables_normalize_mapping_row(row),
                )
                continue
            if not isinstance(row, str):
                normalized_rows.append(
                    FlextCliUtilitiesTablesRenderer._tables_normalize_sequence_row(row),
                )
                continue
            return r[Sequence[t.Cli.TableRow]].fail(c.Cli.OUTPUT_TABLE_ROW_INVALID)

        return r[Sequence[t.Cli.TableRow]].ok(normalized_rows)

    @staticmethod
    def tables_render(
        rows: Sequence[t.Cli.TableRow],
        settings: p.Cli.TableConfig,
    ) -> p.Result[str]:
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
            column_count = 0 if not rows else len(rows[0])
        else:
            column_count = len(headers)

        if colalign is not None and column_count > 0 and len(colalign) > column_count:
            colalign = colalign[:column_count]

        rendered_table = FlextCliUtilitiesTablesRenderer._render(
            rows,
            m.Cli.TableColumnPolicy(headers=headers, colalign=tuple(colalign or ())),
            settings,
        )
        return r[str].ok(rendered_table)


__all__: list[str] = ["FlextCliUtilitiesTablesRenderer"]
