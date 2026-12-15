"""Policy checks for safely parsed OOXML members.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from defusedxml import ElementTree as DefusedET
from defusedxml.common import DefusedXmlException
from flext_core import r

import flext_cli
from flext_cli import m

if TYPE_CHECKING:
    from flext_cli import t


class FlextCliUtilitiesXlsxArchiveChecks:
    """Pure checks over archive metadata and safely parsed XML nodes."""

    # NOTE (multi-agent, mro-j2yt.1): checks consume only policy models and
    # narrow protocols; proposal-specific member or tag rules stay in config.
    @staticmethod
    def _violation(
        kind: t.Cli.XlsxArchiveViolationKind,
        location: str,
        detail: str,
    ) -> m.Cli.XlsxArchiveViolation:
        return m.Cli.XlsxArchiveViolation(kind=kind, location=location, detail=detail)

    @staticmethod
    def _local_name(tag: str) -> str:
        """Return one namespace-independent XML tag name.

        Returns:
            One namespace-independent XML tag name.

        """
        return tag.rpartition("}")[2]

    @classmethod
    def _xml_root(
        cls,
        archive: flext_cli.p.Cli.XlsxArchiveReader,
        member: str,
    ) -> flext_cli.p.Result[flext_cli.p.Cli.XlsxXmlElement]:
        """Read and safely parse one XML archive member.

        Returns:
            The resulting ``p.Result[p.Cli.XlsxXmlElement]``.

        """
        try:
            raw_root = DefusedET.fromstring(
                archive.read(member),
                forbid_dtd=True,
                forbid_entities=True,
                forbid_external=True,
            )
        except (DefusedET.ParseError, DefusedXmlException, KeyError, OSError) as exc:
            detail = str(exc).strip() or exc.__class__.__name__
            return r[flext_cli.p.Cli.XlsxXmlElement].fail(
                f"Invalid OOXML member {member}: {detail}",
                exception=exc,
            )
        # mro-j47u (codex): defusedxml's parsed Element implements the exact port.
        return r[flext_cli.p.Cli.XlsxXmlElement].ok(raw_root)

    @classmethod
    def _worksheet_violations(
        cls,
        root: flext_cli.p.Cli.XlsxXmlElement,
        member: str,
        policy: flext_cli.p.Cli.XlsxArchivePolicy,
    ) -> tuple[m.Cli.XlsxArchiveViolation, ...]:
        violations: tuple[m.Cli.XlsxArchiveViolation, ...] = ()
        for element in root.iter():
            tag = cls._local_name(element.tag)
            if tag in policy.forbidden_worksheet_tags:
                violations = (*violations, cls._violation("worksheet_tag", member, tag))
        return violations

    @classmethod
    def _workbook_violations(
        cls,
        root: flext_cli.p.Cli.XlsxXmlElement,
        member: str,
        policy: flext_cli.p.Cli.XlsxArchivePolicy,
    ) -> tuple[m.Cli.XlsxArchiveViolation, ...]:
        if not policy.reject_defined_names:
            return ()
        return tuple(
            cls._violation("defined_name", member, cls._local_name(element.tag))
            for element in root.iter()
            if cls._local_name(element.tag) == "definedName"
        )

    @classmethod
    def _style_violations(
        cls,
        root: flext_cli.p.Cli.XlsxXmlElement,
        member: str,
        policy: flext_cli.p.Cli.XlsxArchivePolicy,
    ) -> tuple[m.Cli.XlsxArchiveViolation, ...]:
        if not policy.reject_style_protection:
            return ()
        violations: tuple[m.Cli.XlsxArchiveViolation, ...] = ()
        for group in root.iter():
            if (
                cls._local_name(group.tag)
                not in flext_cli.c.Cli.XLSX_STYLE_GROUPS_WITH_PROTECTION
            ):
                continue
            for element in group.iter():
                if cls._local_name(element.tag) != "protection":
                    continue
                locked = element.get("locked")
                hidden = element.get("hidden")
                if (
                    locked not in policy.allowed_locked_tokens
                    or hidden not in policy.allowed_hidden_tokens
                ):
                    detail = f"locked={locked!r}, hidden={hidden!r}"
                    violations = (
                        *violations,
                        cls._violation("style_protection", member, detail),
                    )
        return violations


__all__: tuple[str, ...] = ("FlextCliUtilitiesXlsxArchiveChecks",)
