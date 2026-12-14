"""Generic safe OOXML archive inspector.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from io import BytesIO
from zipfile import BadZipFile, LargeZipFile, ZipFile

from flext_core import r

import flext_cli
from flext_cli import m
from flext_cli._utilities._xlsx import FlextCliUtilitiesXlsxArchiveChecks


class FlextCliUtilitiesXlsxArchive(FlextCliUtilitiesXlsxArchiveChecks):
    """Inspect OOXML bytes against a caller-owned typed policy."""

    # NOTE (multi-agent, mro-j2yt.1): ZIP and XML implementations terminate at
    # this private adapter; consumers receive immutable inspection models.
    @classmethod
    def _inventory(
        cls,
        archive: flext_cli.p.Cli.XlsxArchiveReader,
        policy: flext_cli.p.Cli.XlsxArchivePolicy,
    ) -> m.Cli.XlsxArchiveInventory:
        members: tuple[str, ...] = ()
        blocked: frozenset[str] = frozenset()
        seen: frozenset[str] = frozenset()
        total_size = 0
        violations: tuple[m.Cli.XlsxArchiveViolation, ...] = ()
        for info in archive.infolist():
            member = info.filename
            members = (*members, member)
            total_size += info.file_size
            if member in seen:
                violations = (
                    *violations,
                    cls._violation("duplicate_member", member, "duplicate ZIP member"),
                )
            seen = seen.union((member,))
            if info.file_size > policy.max_member_uncompressed_bytes:
                blocked = blocked.union((member,))
                violations = (
                    *violations,
                    cls._violation("member_size", member, str(info.file_size)),
                )
            if member in policy.forbidden_members:
                violations = (
                    *violations,
                    cls._violation("member", member, "forbidden exact member"),
                )
            for prefix in policy.forbidden_prefixes:
                if member.startswith(prefix):
                    violations = (
                        *violations,
                        cls._violation("member_prefix", member, prefix),
                    )
        if len(members) > policy.max_members:
            violations = (
                *violations,
                cls._violation("member_count", "archive", str(len(members))),
            )
        if total_size > policy.max_total_uncompressed_bytes:
            violations = (
                *violations,
                cls._violation("total_size", "archive", str(total_size)),
            )
        return m.Cli.XlsxArchiveInventory(
            members=members,
            blocked_members=blocked,
            total_uncompressed_bytes=total_size,
            violations=tuple(
                m.Cli.XlsxArchiveViolation.model_validate(item, from_attributes=True)
                for item in violations
            ),
        )

    @classmethod
    def _inspect_archive(
        cls,
        archive: flext_cli.p.Cli.XlsxArchiveReader,
        policy: flext_cli.p.Cli.XlsxArchivePolicy,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxArchiveInspection]:
        inventory = cls._inventory(archive, policy)
        violations = inventory.violations
        workbook_member = flext_cli.c.Cli.XLSX_WORKBOOK_MEMBER
        styles_member = flext_cli.c.Cli.XLSX_STYLES_MEMBER
        if workbook_member not in inventory.members:
            violations = (
                *violations,
                cls._violation(
                    "required_member",
                    workbook_member,
                    "required OOXML member",
                ),
            )
        worksheets = tuple(
            member
            for member in inventory.members
            if member.startswith(flext_cli.c.Cli.XLSX_WORKSHEET_PREFIX)
            and member.endswith(flext_cli.c.Cli.XLSX_XML_SUFFIX)
        )
        if (
            policy.required_worksheet_count is not None
            and len(worksheets) != policy.required_worksheet_count
        ):
            violations = (
                *violations,
                cls._violation(
                    "worksheet_count",
                    "archive",
                    f"expected={policy.required_worksheet_count}, "
                    f"actual={len(worksheets)}",
                ),
            )
        xml_members = tuple(
            member
            for member in (*worksheets, workbook_member, styles_member)
            if member in inventory.members and member not in inventory.blocked_members
        )
        for member in xml_members:
            root_result = cls._xml_root(archive, member)
            if root_result.failure:
                return r[flext_cli.p.Cli.XlsxArchiveInspection].from_failure(
                    root_result
                )
            root = root_result.value
            if member in worksheets:
                violations = (
                    *violations,
                    *cls._worksheet_violations(root, member, policy),
                )
            elif member == workbook_member:
                violations = (
                    *violations,
                    *cls._workbook_violations(root, member, policy),
                )
            else:
                violations = (*violations, *cls._style_violations(root, member, policy))
        inspection = m.Cli.XlsxArchiveInspection(
            member_count=len(inventory.members),
            worksheet_count=len(worksheets),
            total_uncompressed_bytes=inventory.total_uncompressed_bytes,
            violations=tuple(
                m.Cli.XlsxArchiveViolation.model_validate(item, from_attributes=True)
                for item in violations
            ),
            clean=not violations,
        )
        return r[flext_cli.p.Cli.XlsxArchiveInspection].ok(inspection)

    @classmethod
    def inspect_archive(
        cls,
        request: flext_cli.p.Cli.XlsxArchiveInspectionRequest,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxArchiveInspection]:
        """Inspect workbook bytes without extracting or trusting package XML.

        Returns:
            The resulting ``p.Result[p.Cli.XlsxArchiveInspection]``.

        """
        try:
            with ZipFile(BytesIO(request.source)) as archive:
                # mro-j47u (codex): ZipFile already satisfies the typed archive port.
                return cls._inspect_archive(archive, request.policy)
        except (BadZipFile, LargeZipFile, OSError, ValueError) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return r[flext_cli.p.Cli.XlsxArchiveInspection].fail(
                f"{flext_cli.c.Cli.XlsxError.ARCHIVE_INVALID}: {detail}",
                exception=exc,
            )


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxArchive",)
