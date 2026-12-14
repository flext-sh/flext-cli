"""Generic headless recalculation and cache parity for XLSX bytes.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from flext_core import r

import flext_cli
from flext_cli import _utilities
from flext_cli._utilities._xlsx import (
    FlextCliUtilitiesXlsxRecalcEvidence,
    FlextCliUtilitiesXlsxSnapshot,
)


class FlextCliUtilitiesXlsxRecalc(
    FlextCliUtilitiesXlsxSnapshot,
    FlextCliUtilitiesXlsxRecalcEvidence,
):
    """Recalculate formula caches and prove parity through typed evidence."""

    # NOTE (multi-agent, mro-j2yt.1): the headless engine process terminates
    # at this private adapter; process spawning is consumed from the generic
    # processes facade without polluting the XLSX composition order.
    @classmethod
    def recalculate_workbook(
        cls,
        request: flext_cli.p.Cli.XlsxRecalcRequest,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxRecalcResult]:
        """Recalculate every formula cache through the headless office engine.

        Returns:
            The resulting ``p.Result[p.Cli.XlsxRecalcResult]``.

        """
        try:
            return cls._xlsx_recalc_unchecked(request)
        except (OSError, ValueError) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return r[flext_cli.p.Cli.XlsxRecalcResult].fail(
                f"{flext_cli.c.Cli.XlsxError.RECALC_FAILED}: {detail}",
            )

    @staticmethod
    def _xlsx_recalc_unchecked(
        request: flext_cli.p.Cli.XlsxRecalcRequest,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxRecalcResult]:
        with tempfile.TemporaryDirectory(
            prefix=flext_cli.c.Cli.XLSX_RECALC_TEMP_PREFIX,
        ) as workspace:
            workdir = Path(workspace)
            input_dir = workdir / "input"
            output_dir = workdir / "output"
            profile_dir = workdir / flext_cli.c.Cli.XLSX_RECALC_PROFILE_DIR_NAME
            input_dir.mkdir()
            output_dir.mkdir()
            profile_dir.mkdir()
            source_path = input_dir / flext_cli.c.Cli.XLSX_RECALC_SOURCE_NAME
            source_path.write_bytes(request.source)
            executable, *arguments = flext_cli.c.Cli.XLSX_RECALC_COMMAND
            started = _utilities.FlextCliUtilitiesProcesses.process_start(
                (
                    executable,
                    f"{flext_cli.c.Cli.XLSX_RECALC_USER_PROFILE_ARGUMENT_PREFIX}{profile_dir.as_uri()}",
                    *arguments,
                    str(output_dir),
                    str(source_path),
                ),
                cwd=workdir,
            )
            if started.failure:
                return (
                    r[flext_cli.p.Cli.XlsxRecalcResult]
                    .from_failure(
                        started,
                    )
                    .map_error(
                        lambda error: (
                            f"{flext_cli.c.Cli.XlsxError.RECALC_FAILED}: {error}"
                        ),
                    )
                )
            process = started.value
            completed = process.wait(
                timeout=flext_cli.c.Cli.XLSX_RECALC_TIMEOUT_SECONDS
            )
            if completed.failure:
                killed = process.kill()
                detail = completed.error or "process wait failed"
                if killed.failure:
                    detail = f"{detail}; kill failed: {killed.error}"
                return r[flext_cli.p.Cli.XlsxRecalcResult].fail(
                    f"{flext_cli.c.Cli.XlsxError.RECALC_FAILED}: {detail}",
                )
            if completed.value != 0:
                detail = process.stderr.strip() or process.stdout.strip()
                return r[flext_cli.p.Cli.XlsxRecalcResult].fail(
                    f"{flext_cli.c.Cli.XlsxError.RECALC_FAILED}: "
                    f"exit={completed.value}:"
                    f" {detail}",
                )
            content = (
                output_dir / flext_cli.c.Cli.XLSX_RECALC_SOURCE_NAME
            ).read_bytes()
        return r[flext_cli.p.Cli.XlsxRecalcResult].ok(
            flext_cli.m.Cli.XlsxRecalcResult(content=content)
        )

    @classmethod
    def verify_recalculation_parity(
        cls,
        request: flext_cli.p.Cli.XlsxRecalcParityRequest,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxRecalcParityReport]:
        """Recalculate and compare cached values against source formulas.

        Returns:
            The resulting ``p.Result[p.Cli.XlsxRecalcParityReport]``.

        """
        formula_snapshot = cls.snapshot_workbook(
            flext_cli.m.Cli.XlsxSnapshotRequest(source=request.source, data_only=False),
        )
        if formula_snapshot.failure:
            return (
                r[flext_cli.p.Cli.XlsxRecalcParityReport]
                .from_failure(
                    formula_snapshot,
                )
                .map_error(
                    lambda error: f"{flext_cli.c.Cli.XlsxError.PARITY_FAILED}: {error}",
                )
            )
        recalculated = cls.recalculate_workbook(
            flext_cli.m.Cli.XlsxRecalcRequest(source=request.source),
        )
        if recalculated.failure:
            return (
                r[flext_cli.p.Cli.XlsxRecalcParityReport]
                .from_failure(
                    recalculated,
                )
                .map_error(
                    lambda error: f"{flext_cli.c.Cli.XlsxError.PARITY_FAILED}: {error}",
                )
            )
        value_snapshot = cls.snapshot_workbook(
            flext_cli.m.Cli.XlsxSnapshotRequest(
                source=recalculated.value.content,
                data_only=True,
            ),
        )
        if value_snapshot.failure:
            return r[flext_cli.p.Cli.XlsxRecalcParityReport].fail(
                f"{flext_cli.c.Cli.XlsxError.PARITY_FAILED}: {value_snapshot.error}",
            )
        cache_evidence = cls._formula_cache_evidence(recalculated.value.content)
        if cache_evidence.failure:
            return r[flext_cli.p.Cli.XlsxRecalcParityReport].fail(
                f"{flext_cli.c.Cli.XlsxError.PARITY_FAILED}: {cache_evidence.error}",
            )
        uncached_cells, empty_result_cells = cache_evidence.value
        error_cells: tuple[str, ...] = ()
        for sheet in value_snapshot.value.sheets:
            for cell in sheet.cells:
                if cell.formula is None:
                    continue
                value = cell.value
                if isinstance(
                    value, flext_cli.m.Cli.XlsxTextValue
                ) and value.value.startswith(
                    flext_cli.c.Cli.XLSX_ERROR_CELL_PREFIX,
                ):
                    error_cells = (*error_cells, f"{sheet.name}!{cell.coordinate}")
        formula_count = formula_snapshot.value.formula_count
        count_matches = (
            request.expected_formula_count is None
            or formula_count == request.expected_formula_count
        )
        report = flext_cli.m.Cli.XlsxRecalcParityReport(
            content=recalculated.value.content,
            recalculated=True,
            formula_count=formula_count,
            error_cells=error_cells,
            uncached_cells=uncached_cells,
            empty_result_cells=empty_result_cells,
            ok=not error_cells and not uncached_cells and count_matches,
        )
        return r[flext_cli.p.Cli.XlsxRecalcParityReport].ok(report)


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxRecalc",)
