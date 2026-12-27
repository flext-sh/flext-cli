"""Heavy engines load only when their public operation runs.

`openpyxl`, `python-docx`, `python-pptx`, and `networkx` are hard dependencies,
but every CLI imports the utility namespace. The XLSX, DOCX, PPTX, and DAG
facades therefore delegate to their `_xlsx`, `_docx`, `_pptx`, and `_dag`
adapter packages, which load on first use: importing the namespace or the
public API loads none of them.

These probes run in a fresh interpreter because `sys.modules` is global: once
any earlier test in the session has imported a document module, an in-process
assertion would silently pass. The child is launched through the project's own
`process_start` primitive rather than `subprocess` directly.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys

import pytest

from tests import c, m, settings, tm, u

pytestmark = [pytest.mark.slow]


def _loaded_heavy_modules(import_statement: str) -> frozenset[str]:
    """Report which document stacks a fresh interpreter loads for one import.

    Returns:
        The resulting ``frozenset[str]``.

    """
    code = (
        "import sys\n"
        f"{import_statement}\n"
        f"heavy = {tuple(c.Tests.DOCUMENT_STACK_MODULES)!r}\n"
        "print(','.join(sorted(n for n in heavy if n in sys.modules)))\n"
    )
    reported = tm.ok(
        u.Cli.run(
            [sys.executable, "-c", code],
            m.Cli.RunRequest(timeout=int(settings.cli_process_heartbeat_seconds)),
        ).map(lambda output: output.stdout.strip()),
    )
    return frozenset(reported.split(",")) if reported else frozenset()


class TestsFlextCliDocumentFacadesAreLazy:
    """No heavy engine loads with the namespace; each loads on its operation."""

    @staticmethod
    def test_letter_import_defers_document_engines() -> None:
        """Observe every export independently, including after an earlier violation."""
        loaded = {
            letter: sorted(_loaded_heavy_modules(f"from flext_cli import {letter}"))
            for letter in ("c", "t", "p", "m", "u", "cli", "main")
        }
        tm.that({key: names for key, names in loaded.items() if names}, eq={})

    @staticmethod
    def test_xlsx_range_has_one_native_owner() -> None:
        """Check that lookup reaches the actual operation once through the MRO."""
        owners = [
            base.__name__ for base in u.Cli.__mro__ if "xlsx_parse_range" in vars(base)
        ]
        tm.that(owners, eq=["FlextCliUtilitiesXlsxAddresses"])

    @staticmethod
    def test_utilities_namespace_loads_no_heavy_engine() -> None:
        loaded = _loaded_heavy_modules(
            "from flext_cli import u\n_ = u.Cli",
        )
        tm.that(loaded, eq=frozenset[str]())

    @pytest.mark.slow
    @staticmethod
    def test_cli_entry_import_loads_no_heavy_engine() -> None:
        loaded = _loaded_heavy_modules("from flext_cli import cli\n_ = cli")
        tm.that(loaded, eq=frozenset[str]())

    @staticmethod
    def test_configuration_has_one_owner_and_defers_schema_validation() -> None:
        loaded = _loaded_heavy_modules(
            "from flext_cli import FlextCliUtilitiesCli, u\n"
            "for name in ('config_decode', 'config_load', 'schema_validate'):\n"
            "    assert getattr(u.Cli, name) is getattr(FlextCliUtilitiesCli, name)\n"
            "    owners = [base.__name__ for base in u.Cli.__mro__ if name in "
            "vars(base)]\n"
            "    assert owners == ['FlextCliUtilitiesConfig']",
        )
        tm.that(loaded, eq=frozenset[str]())

    @staticmethod
    def test_markdown_parser_loads_on_first_fence_query() -> None:
        loaded = _loaded_heavy_modules(
            "from flext_cli import u\nu.Cli.markdown_fences('sample')",
        )
        tm.ok("markdown_it" in loaded)

    @staticmethod
    def test_dag_operation_still_resolves_through_the_utility_facade() -> None:
        loaded = _loaded_heavy_modules(
            "from flext_cli import u\nu.Cli.dag_closure({'a': frozenset()}, "
            "frozenset({'a'}))",
        )
        tm.ok("networkx" in loaded)

    @staticmethod
    def test_xlsx_method_lookup_keeps_the_engine_unloaded() -> None:
        """Resolving the public method must not initialize the workbook engine."""
        loaded = _loaded_heavy_modules(
            "from flext_cli import u\n"
            "operation = u.Cli.xlsx_parse_range\n"
            "assert callable(operation)",
        )
        tm.fail("openpyxl" in loaded)

    @staticmethod
    def test_xlsx_operation_still_resolves_through_the_utility_facade() -> None:
        loaded = _loaded_heavy_modules(
            "from flext_cli import m, u\n"
            "request = m.Cli.XlsxParseRangeRequest(reference='A1')\n"
            "area = u.Cli.xlsx_parse_range(request).unwrap()\n"
            "assert area.first.row == area.first.column == 1\n"
            "assert area.first == area.last",
        )
        tm.ok("openpyxl" in loaded)

    @staticmethod
    def test_docx_operation_still_resolves_through_the_utility_facade() -> None:
        loaded = _loaded_heavy_modules(
            "from flext_cli import u\nu.Cli.docx_read(b'not-a-document')",
        )
        tm.ok("docx" in loaded)

    @staticmethod
    def test_pptx_operation_still_resolves_through_the_utility_facade() -> None:
        loaded = _loaded_heavy_modules(
            "from flext_cli import u\nu.Cli.read_presentation(b'not-a-presentation')",
        )
        tm.ok("pptx" in loaded)


__all__: list[str] = []
