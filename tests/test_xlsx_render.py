"""Model-driven XLSX rendering contract tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import datetime as dt
import gc
from io import BytesIO
from typing import TYPE_CHECKING
from zipfile import ZipFile

import pytest
from flext_infra import FlextInfraTestRunner
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from openpyxl.workbook.defined_name import DefinedName

from tests import c, m, tm, u

if TYPE_CHECKING:
    from openpyxl.worksheet.worksheet import Worksheet

    from tests import p


if TYPE_CHECKING:
    from pathlib import Path


def _defined_name_workbook() -> bytes:
    workbook = Workbook()
    sheet = workbook.worksheets[0]
    sheet.title = "Data"
    sheet["A1"] = 17
    sheet["A2"] = "second"
    workbook.defined_names.add(DefinedName("ScalarValue", attr_text="'Data'!$A$1"))
    workbook.defined_names.add(DefinedName("RangeValues", attr_text="'Data'!$A$1:$A$2"))
    workbook.defined_names.add(DefinedName("MalformedValue", attr_text='"constant"'))
    target = BytesIO()
    workbook.save(target)
    return target.getvalue()


def _workbook_without_member(missing_member: str) -> bytes:
    """Build an inspected workbook with one native ZIP member removed.

    Returns:
        Workbook bytes accepted by the public archive inspector.

    """
    original = BytesIO()
    Workbook().save(original)
    template = BytesIO()
    with ZipFile(original) as source, ZipFile(template, "w") as destination:
        tm.ok(missing_member in source.namelist())
        for member in source.infolist():
            if member.filename != missing_member:
                destination.writestr(member, source.read(member))
    content = template.getvalue()
    inspection = tm.ok(
        u.Cli.xlsx_inspect(
            m.Cli.XlsxArchiveInspectionRequest(
                source=content,
                policy=m.Cli.XlsxArchivePolicy(),
            ),
        ),
    )
    tm.ok(inspection.clean)
    return content


class TestsFlextCliXlsxRender:
    """Behavioral contract validated by this module."""

    @staticmethod
    def test_xlsx_template_failure_preserves_native_cause() -> None:
        """A missing OPC member retains the native load failure and traceback."""
        missing_member = "[Content_Types].xml"
        content = _workbook_without_member(missing_member)
        plan = m.Cli.XlsxWorkbookPlan(
            sheets=(
                m.Cli.XlsxSheetPlan(
                    name="Evidence",
                    layout=m.Cli.XlsxSheetLayoutPlan(),
                    rules=m.Cli.XlsxSheetRulesPlan(),
                ),
            ),
        )
        result = u.Cli.xlsx_render(
            m.Cli.XlsxRenderRequest(plan=plan, template=content),
        )
        tm.that(tm.fail(result), has=str(c.Cli.XlsxError.WORKBOOK_LOAD_FAILED))
        exception = tm.instance(result.exception, KeyError)
        tm.that(str(exception), has=missing_member)
        tm.that(exception.__traceback__, none=False)
        with FlextInfraTestRunner.nodes.raises(KeyError) as raised:
            _ = result.value
        tm.ok(raised.value is exception)

    @staticmethod
    def test_xlsx_defined_name_load_failure_preserves_native_cause() -> None:
        """A load failure precedes name lookup and retains the native cause."""
        missing_member = "[Content_Types].xml"
        content = _workbook_without_member(missing_member)
        result = u.Cli.xlsx_defined_name_values(
            m.Cli.XlsxDefinedNameValuesRequest(source=content, name="MissingValue"),
        )
        error_prefix = (
            f"{c.Cli.XlsxError.DEFINED_NAME_INVALID}: "
            f"{c.Cli.XlsxError.WORKBOOK_LOAD_FAILED}: "
        )
        u.Tests.assert_document_failure(result, KeyError, error_code=error_prefix)
        tm.that(result.error, eq=f"{error_prefix}{result.exception}")
        tm.that(str(result.exception), has=missing_member)

    @staticmethod
    def test_xlsx_snapshot_load_failure_preserves_native_cause() -> None:
        """A snapshot retains the native failure from loading its workbook."""
        missing_member = "[Content_Types].xml"
        content = _workbook_without_member(missing_member)
        result = u.Cli.xlsx_snapshot(
            m.Cli.XlsxSnapshotRequest(source=content),
        )
        u.Tests.assert_document_failure(
            result,
            KeyError,
            error_code=str(c.Cli.XlsxError.WORKBOOK_LOAD_FAILED),
        )
        tm.that(result.error, has="Workbook snapshot failed")
        tm.that(str(result.exception), has=missing_member)

    @staticmethod
    def test_xlsx_recalc_parity_load_failure_preserves_native_cause() -> None:
        """Parity retains a native snapshot failure before starting recalculation."""
        missing_member = "[Content_Types].xml"
        content = _workbook_without_member(missing_member)
        result = u.Cli.xlsx_recalc_parity(
            m.Cli.XlsxRecalcParityRequest(source=content),
        )
        u.Tests.assert_document_failure(
            result,
            KeyError,
            error_code=str(c.Cli.XlsxError.PARITY_FAILED),
        )
        tm.that(result.error, has="Workbook snapshot failed")
        tm.that(result.error, has=str(c.Cli.XlsxError.WORKBOOK_LOAD_FAILED))
        tm.that(str(result.exception), has=missing_member)

    @staticmethod
    def test_xlsx_recalc_spawn_failure_preserves_native_cause(tmp_path: Path) -> None:
        """Recalculation retains the native error when its engine cannot start."""
        source = _defined_name_workbook()
        with tm.scope(env={"PATH": str(tmp_path)}):
            result = u.Cli.xlsx_recalc(m.Cli.XlsxRecalcRequest(source=source))

        u.Tests.assert_document_failure(
            result,
            FileNotFoundError,
            error_code=str(c.Cli.XlsxError.RECALC_FAILED),
        )
        tm.that(
            result.error,
            has=f"execution error: {c.Cli.XLSX_RECALC_COMMAND[0]} ",
        )

    @staticmethod
    def test_xlsx_recalc_parity_spawn_failure_preserves_native_cause(
        tmp_path: Path,
    ) -> None:
        """Parity retains the native spawn failure after a valid source snapshot."""
        source = _defined_name_workbook()
        snapshot = u.Cli.xlsx_snapshot(
            m.Cli.XlsxSnapshotRequest(source=source, data_only=False),
        )
        tm.ok(snapshot)
        with tm.scope(env={"PATH": str(tmp_path)}):
            result = u.Cli.xlsx_recalc_parity(
                m.Cli.XlsxRecalcParityRequest(source=source),
            )

        error_prefix = (
            f"{c.Cli.XlsxError.PARITY_FAILED}: {c.Cli.XlsxError.RECALC_FAILED}: "
        )
        tm.that(
            result.error,
            has=f"{error_prefix}execution error: {c.Cli.XLSX_RECALC_COMMAND[0]} ",
        )
        u.Tests.assert_document_failure(
            result,
            FileNotFoundError,
            error_code=error_prefix,
        )

    @staticmethod
    def test_xlsx_defined_name_values_resolves_cached_scalar() -> None:
        """Test xlsx defined name values resolves cached scalar."""
        source = _defined_name_workbook()

        result = u.Cli.xlsx_defined_name_values(
            m.Cli.XlsxDefinedNameValuesRequest(source=source, name="ScalarValue"),
        )

        tm.that(result.success, eq=True, msg=result.error)
        tm.that(result.value.name, eq="ScalarValue")
        tm.that(len(result.value.cells), eq=1)
        tm.that(result.value.cells[0].sheet, eq="Data")
        tm.that(result.value.cells[0].coordinate, eq="A1")
        tm.that(result.value.cells[0].value.kind, eq="integer")
        scalar = result.value.cells[0].value
        if not isinstance(scalar, m.Cli.XlsxIntegerValue):
            pytest.fail(f"expected integer cell value, got {scalar.kind}")
        tm.that(scalar.value, eq=17)

    @staticmethod
    def test_xlsx_defined_name_values_resolves_cached_range() -> None:
        """Test xlsx defined name values resolves cached range."""
        source = _defined_name_workbook()

        result = u.Cli.xlsx_defined_name_values(
            m.Cli.XlsxDefinedNameValuesRequest(source=source, name="RangeValues"),
        )

        tm.that(result.success, eq=True, msg=result.error)
        tm.that(
            tuple((cell.coordinate, cell.value.kind) for cell in result.value.cells),
            eq=(("A1", "integer"), ("A2", "text")),
        )

    @staticmethod
    def test_xlsx_defined_name_values_fails_when_name_is_missing() -> None:
        """Test xlsx defined name values fails when name is missing."""
        source = _defined_name_workbook()

        result = u.Cli.xlsx_defined_name_values(
            m.Cli.XlsxDefinedNameValuesRequest(source=source, name="MissingValue"),
        )

        tm.fail(result.success)
        tm.that(result.error, has="xlsx_defined_name_missing")

    @staticmethod
    def test_xlsx_defined_name_values_fails_for_non_range_name() -> None:
        """Test xlsx defined name values fails for non range name."""
        source = _defined_name_workbook()

        result = u.Cli.xlsx_defined_name_values(
            m.Cli.XlsxDefinedNameValuesRequest(source=source, name="MalformedValue"),
        )

        tm.fail(result.success)
        tm.that(result.error, has="xlsx_defined_name_invalid")

    @staticmethod
    def test_xlsx_datetime_rejects_unrepresentable_timezone() -> None:
        """XLSX ingress fails before vendor serialization for aware datetimes."""
        with FlextInfraTestRunner.nodes.raises(
            ValueError, match="Input should not have timezone info"
        ):
            m.Cli.XlsxDateTimeValue(value=dt.datetime(2026, 7, 13, tzinfo=dt.UTC))

    @staticmethod
    def test_xlsx_render_executes_typed_runtime_plan() -> None:
        """One immutable plan owns formulas, rules, tables, names, and protection."""
        template = _styled_template()
        style_name = template.style_map[0].style_name
        plan = _typed_runtime_plan(style_name)
        result = u.Cli.xlsx_render(
            m.Cli.XlsxRenderRequest.model_validate({
                "template": template.content,
                "plan": plan,
            }),
        )
        tm.ok(result.success)
        tm.ok(result.value.plan is plan)
        data = _assert_rendered_workbook(result.value.content, style_name)
        _assert_xlsx_snapshot(
            result.value.content, style_name, data.protection.password
        )

    @staticmethod
    def test_xlsx_plan_failure_preserves_native_cause() -> None:
        """Invalid worksheet names retain the native preparation failure."""
        plan = m.Cli.XlsxWorkbookPlan(
            sheets=(
                m.Cli.XlsxSheetPlan(
                    name="Invalid/Name",
                    layout=m.Cli.XlsxSheetLayoutPlan(),
                    rules=m.Cli.XlsxSheetRulesPlan(),
                ),
            ),
        )

        result = u.Cli.xlsx_render(m.Cli.XlsxRenderRequest(plan=plan))

        u.Tests.assert_document_failure(
            result, ValueError, error_code=str(c.Cli.XlsxError.RENDER_FAILED)
        )

    @staticmethod
    def test_xlsx_serialization_failure_preserves_native_cause() -> None:
        """The shared byte serializer retains the real workbook saver failure."""
        plan = m.Cli.XlsxWorkbookPlan(
            sheets=(
                m.Cli.XlsxSheetPlan(
                    name="Hidden",
                    layout=m.Cli.XlsxSheetLayoutPlan(
                        view=m.Cli.XlsxViewPlan(visibility="hidden"),
                    ),
                    rules=m.Cli.XlsxSheetRulesPlan(),
                ),
            ),
        )

        u.Tests.assert_document_failure(
            u.Cli.xlsx_render(m.Cli.XlsxRenderRequest(plan=plan)),
            ValueError,
            error_code=str(c.Cli.XlsxError.SERIALIZE_FAILED),
        )
        gc.collect()


def _styled_template() -> p.Cli.XlsxStyleTemplateResult:
    """Build a workbook with a styled cell and extract its style template.

    Returns:
        The extracted runtime style template value.

    """
    source_workbook = Workbook()
    source_cell = source_workbook.worksheets[0]["A1"]
    source_cell.value = "visual"
    source_cell.font = Font(name="Aptos", bold=True, color="FFFFFFFF")
    source = BytesIO()
    source_workbook.save(source)
    template_result = u.Cli.xlsx_style_template(
        m.Cli.XlsxStyleTemplateRequest(
            source=source.getvalue(),
            style_name_prefix="runtime",
        ),
    )
    tm.ok(template_result.success)
    return template_result.value


def _typed_runtime_plan(style_name: str) -> p.Cli.XlsxWorkbookPlan:
    """Build the immutable runtime plan owning formulas, rules, and protection.

    Args:
        style_name: Name of the extracted runtime style to apply.

    Returns:
        The typed workbook plan.

    """
    data_area = m.Cli.XlsxCellRange(
        first=m.Cli.XlsxCellAddress(row=1, column=1),
        last=m.Cli.XlsxCellAddress(row=2, column=2),
    )
    value_area = m.Cli.XlsxCellRange(
        first=m.Cli.XlsxCellAddress(row=2, column=2),
        last=m.Cli.XlsxCellAddress(row=2, column=2),
    )
    return m.Cli.XlsxWorkbookPlan(
        sheets=(
            m.Cli.XlsxSheetPlan(
                name="Data",
                cells=(
                    m.Cli.XlsxCellPlan(
                        at=m.Cli.XlsxCellAddress(row=1, column=1),
                        value=m.Cli.XlsxTextValue(value="Item"),
                        style=style_name,
                    ),
                    m.Cli.XlsxCellPlan(
                        at=m.Cli.XlsxCellAddress(row=1, column=2),
                        value=m.Cli.XlsxTextValue(value="Total"),
                        style=style_name,
                    ),
                    m.Cli.XlsxCellPlan(
                        at=m.Cli.XlsxCellAddress(row=2, column=1),
                        value=m.Cli.XlsxTextValue(value="Example"),
                        style=style_name,
                    ),
                    m.Cli.XlsxCellPlan(
                        at=m.Cli.XlsxCellAddress(row=2, column=2),
                        value=m.Cli.XlsxFormulaValue(value="=1+1"),
                        style=style_name,
                    ),
                ),
                tables=(
                    m.Cli.XlsxTablePlan(
                        name="DataTable",
                        area=data_area,
                        style="TableStyleMedium2",
                    ),
                ),
                layout=m.Cli.XlsxSheetLayoutPlan(
                    freeze_pane=m.Cli.XlsxFreezePanePlan(
                        at=m.Cli.XlsxCellAddress(row=2, column=1),
                    ),
                ),
                rules=m.Cli.XlsxSheetRulesPlan(
                    validations=(
                        m.Cli.XlsxListValidationPlan(
                            area=value_area,
                            source=m.Cli.XlsxInlineListSource(
                                values=(c.ParserBooleanToken.ONE, "2")
                            ),
                            messages=m.Cli.XlsxValidationMessages(),
                        ),
                    ),
                    conditional_formats=(
                        m.Cli.XlsxFormulaFormatPlan(
                            area=value_area,
                            expressions=("B2>1",),
                            style=style_name,
                        ),
                    ),
                    protection=m.Cli.XlsxSheetProtectionPlan(
                        credential=m.Cli.XlsxPlainProtectionCredential(value="secret"),
                        permissions=m.Cli.XlsxProtectionPermissions(
                            allow_select_unlocked=True,
                        ),
                        cells=(
                            m.Cli.XlsxCellProtectionPlan(
                                area=value_area,
                                locked=True,
                                hidden=True,
                            ),
                        ),
                    ),
                ),
            ),
            m.Cli.XlsxSheetPlan(
                name="Summary",
                cells=(),
                tables=(),
                layout=m.Cli.XlsxSheetLayoutPlan(),
                rules=m.Cli.XlsxSheetRulesPlan(),
            ),
        ),
        defined_names=(
            m.Cli.XlsxRangeDefinedNamePlan(
                name="DataRange",
                sheet="Data",
                area=data_area,
            ),
        ),
    )


def _assert_rendered_workbook(content: bytes, style_name: str) -> Worksheet:
    """Assert the rendered workbook carries formulas, styles, and protection.

    Args:
        content: Rendered workbook bytes.
        style_name: Expected runtime style name.

    Returns:
        The first rendered worksheet.

    """
    rendered = load_workbook(BytesIO(content), data_only=False)
    tm.that(tuple(rendered.sheetnames), eq=("Data", "Summary"))
    data = rendered.worksheets[0]
    tm.that(data["B2"].value, eq="=1+1")
    tm.that(data["B2"].style, eq=style_name)
    tm.ok(data["B2"].protection.locked)
    tm.ok(data["B2"].protection.hidden)
    tm.ok(data.protection.sheet)
    tm.ok("DataTable" in data.tables)
    tm.that(len(data.data_validations.dataValidation), eq=1)
    tm.that(len(data.conditional_formatting), eq=1)
    tm.ok("DataRange" in rendered.defined_names)
    tm.ok(rendered.calculation.fullCalcOnLoad)
    return data


def _assert_xlsx_snapshot(
    content: bytes,
    style_name: str,
    legacy_password: str,
) -> None:
    """Assert typed and cached snapshots agree with the rendered workbook."""
    snapshot = u.Cli.xlsx_snapshot(
        m.Cli.XlsxSnapshotRequest(source=content, data_only=False),
    )
    cached = u.Cli.xlsx_snapshot(
        m.Cli.XlsxSnapshotRequest(source=content, data_only=True),
    )
    tm.that(snapshot.success, eq=True, msg=snapshot.error)
    tm.that(cached.success, eq=True, msg=cached.error)
    tm.that(tuple(item.name for item in snapshot.value.sheets), eq=("Data", "Summary"))
    data_snapshot = snapshot.value.sheets[0]
    formula_cell = next(item for item in data_snapshot.cells if item.coordinate == "B2")
    cached_formula_cell = next(
        item for item in cached.value.sheets[0].cells if item.coordinate == "B2"
    )
    tm.that(formula_cell.value.kind, eq="formula")
    tm.that(formula_cell.formula, eq="=1+1")
    tm.that(formula_cell.style_name, eq=style_name)
    tm.that(cached_formula_cell.value.kind, eq="blank")
    tm.that(cached_formula_cell.formula, eq="=1+1")
    tm.that(snapshot.value.formula_count, eq=1)
    tm.that(snapshot.value.literal_count, eq=3)
    tm.that(cached.value.formula_count, eq=1)
    tm.that(data_snapshot.data_validation_count, eq=1)
    tm.that(data_snapshot.conditional_format_count, eq=1)
    tm.ok(data_snapshot.protection.enabled)
    tm.that(data_snapshot.protection.legacy_password_hash, eq=legacy_password)
    tm.that(data_snapshot.tables[0].reference, eq="A1:B2")
    tm.that(snapshot.value.defined_names[0].name, eq="DataRange")
