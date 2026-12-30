"""Safe byte IO for the private openpyxl adapter.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from datetime import UTC, datetime
from io import BytesIO
from typing import TYPE_CHECKING
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

from flext_cli import c, m, r, t
from flext_cli._utilities import FlextCliUtilitiesFiles
from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxArchive, engine

if TYPE_CHECKING:
    from flext_cli import p


class FlextCliUtilitiesXlsxWorkbookIo(FlextCliUtilitiesXlsxArchive):
    """Terminate workbook implementation objects at a bytes-only boundary."""

    # NOTE (multi-agent, mro-j2yt.1): source bytes pass the safe OOXML
    # inventory before openpyxl receives them; workbook objects stay private.
    @classmethod
    def _load_workbook(
        cls,
        source: bytes,
        *,
        data_only: bool = False,
    ) -> p.Result[t.Cli.XlsxWorkbook]:
        inspection_request = m.Cli.XlsxArchiveInspectionRequest(
            source=source,
            policy=m.Cli.XlsxArchivePolicy(),
        )
        inspection_result = cls.xlsx_inspect(inspection_request)
        if inspection_result.failure:
            return r[engine.Workbook].from_failure(inspection_result)
        inspection = inspection_result.value
        if not inspection.clean:
            detail = "; ".join(
                f"{item.kind}:{item.location}:{item.detail}"
                for item in inspection.violations
            )
            return r[engine.Workbook].fail(
                f"{c.Cli.XlsxError.ARCHIVE_POLICY_VIOLATION}: {detail}",
            )
        try:
            workbook = engine.load_workbook(
                BytesIO(source),
                read_only=False,
                data_only=data_only,
                keep_links=True,
                rich_text=False,
            )
        except (
            BadZipFile,
            engine.InvalidFileException,
            KeyError,
            OSError,
            ValueError,
        ) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return r[engine.Workbook].fail(
                f"{c.Cli.XlsxError.WORKBOOK_LOAD_FAILED}: {detail}",
                exception=exc,
            )
        return r[engine.Workbook].ok(workbook)

    @staticmethod
    def _new_workbook() -> t.Cli.XlsxWorkbook:
        """Create one editable workbook with the implementation default sheet.

        Returns:
            The resulting ``Workbook``.

        """
        return engine.Workbook(write_only=False, iso_dates=False)

    @staticmethod
    def _serialize_workbook(workbook: t.Cli.XlsxWorkbook) -> p.Result[bytes]:
        """Serialize one private workbook to immutable bytes.

        Returns:
            The resulting ``p.Result[bytes]``.

        """

        def save(target: BytesIO) -> None:
            with ZipFile(target, "w", ZIP_DEFLATED, allowZip64=True) as archive:
                workbook.properties.modified = datetime.now(tz=UTC).replace(tzinfo=None)
                engine.ExcelWriter(workbook, archive).save()

        return FlextCliUtilitiesFiles.files_save_bytes(
            save,
            str(c.Cli.XlsxError.SERIALIZE_FAILED),
            catch=(KeyError, OSError, TypeError, ValueError),
        )


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxWorkbookIo",)
