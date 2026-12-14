"""Split test model namespace.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, ClassVar

from flext_cli import m
from tests import c, t

if TYPE_CHECKING:
    from typing import Self


class TestsFlextCliModelsRuntime:
    """Split test model namespace."""

    class ApiResponse(m.BaseModel):
        """API response for type scenario tests -- Pydantic v2."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(extra="forbid")
        status: Annotated[str, m.Field(description="Status")]
        data: Annotated[t.JsonMapping | None, m.Field(description="Payload")] = None
        message: Annotated[str, m.Field(description="Message")]
        error: Annotated[str | None, m.Field(description="Error")] = None

    class ModelCommandSample(m.BaseModel):
        """Target model for model_command tests."""

        name: Annotated[str, m.Field(description="Required command name")]
        value: Annotated[int, m.Field(description="Command value with default")] = 42

    class ModelCommandNullable(m.BaseModel):
        """Target model exercising nullable optional fields."""

        name: Annotated[str, m.Field(description="Required command name")]
        optional: Annotated[str | None, m.Field(description="Optional value")] = None

    class ModelCommandRequired(m.BaseModel):
        """Target model with only required fields."""

        key: Annotated[str, m.Field(description="Required key")]
        count: Annotated[int, m.Field(description="Required count")]

    class ModelCommandTyped(m.BaseModel):
        """Target model whose options Typer would coerce: the model owns them."""

        root: Annotated[Path, m.Field(description="Required root path")]
        count: Annotated[int, m.Field(description="Item count")] = 1
        ratio: Annotated[float, m.Field(description="Ratio")] = 0.5
        roots: Annotated[tuple[Path, ...], m.Field(description="Extra roots")] = ()
        output: Annotated[c.Cli.OutputFormats, m.Field(description="Format")] = (
            c.Cli.OutputFormats.JSON
        )

    class ModelCommandHiddenInput(m.BaseModel):
        """Target model that hides rejected input in its validation errors."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(hide_input_in_errors=True)
        count: Annotated[int, m.Field(description="Item count")] = 1

    class RuntimeCommandCase(m.BaseModel):
        """Runtime command parametrization case."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(frozen=True)

        case_id: Annotated[str, m.Field(description="Pytest case id")]
        command: Annotated[Sequence[str], m.Field(description="Command argv")]
        timeout: Annotated[
            int | None,
            m.Field(description="Optional timeout in seconds"),
        ] = None
        env: Annotated[
            Mapping[str, str] | None,
            m.Field(description="Optional child environment overrides"),
        ] = None
        use_tmp_path: Annotated[
            bool,
            m.Field(description="Use pytest tmp_path as cwd"),
        ] = False
        input_data: Annotated[
            str | bytes | None,
            m.Field(description="Optional stdin payload (text or binary)"),
        ] = None
        expect_success: Annotated[
            bool,
            m.Field(description="Whether command should succeed"),
        ] = True
        stdout_has: Annotated[str, m.Field(description="Expected stdout substring")] = (
            ""
        )
        stderr_has: Annotated[str, m.Field(description="Expected stderr substring")] = (
            ""
        )
        exit_code: Annotated[
            int | None,
            m.Field(description="Expected exit code when applicable"),
        ] = None
        expected: Annotated[str, m.Field(description="Expected captured output")] = ""
        error_has: Annotated[str, m.Field(description="Expected error substring")] = ""
        timed_out: Annotated[
            bool,
            m.Field(description="Whether the run must end owned-timeout"),
        ] = False

        @staticmethod
        def id_for(case: TestsFlextCliModelsRuntime.RuntimeCommandCase) -> str:
            """Return pytest id for one case.

            Returns:
                Pytest id for one case.

            """
            return case.case_id

        @classmethod
        def unchecked_cases(cls) -> tuple[Self, ...]:
            """Cases for raw command execution.

            Returns:
                The resulting ``tuple[Self, ...],``.

            """
            return (
                cls.model_validate({
                    "case_id": "echo",
                    c.HandlerMode.COMMAND: ("echo", "hello"),
                    "exit_code": 0,
                    "stdout_has": "hello",
                }),
                cls.model_validate({
                    "case_id": "stderr",
                    c.HandlerMode.COMMAND: ("sh", "-c", "echo error >&2"),
                    "exit_code": 0,
                    "stderr_has": "error",
                }),
                cls.model_validate({
                    "case_id": "nonzero-exit",
                    c.HandlerMode.COMMAND: ("sh", "-c", "exit 42"),
                    "exit_code": 42,
                }),
                cls.model_validate({
                    "case_id": "cwd",
                    c.HandlerMode.COMMAND: ("pwd",),
                    "exit_code": 0,
                    "use_tmp_path": True,
                }),
                cls.model_validate({
                    "case_id": "env",
                    c.HandlerMode.COMMAND: ("sh", "-c", "echo $TEST_VAR"),
                    "env": {"TEST_VAR": "raw_value"},
                    "exit_code": 0,
                    "stdout_has": "raw_value",
                }),
                cls.model_validate({
                    "case_id": "input",
                    c.HandlerMode.COMMAND: ("cat",),
                    "exit_code": 0,
                    "input_data": b'{"type":"RECORD"}',
                    "stdout_has": '{"type":"RECORD"}',
                }),
                cls.model_validate({
                    "case_id": "input-str",
                    c.HandlerMode.COMMAND: ("cat",),
                    "exit_code": 0,
                    "input_data": "text-stdin-payload",
                    "stdout_has": "text-stdin-payload",
                }),
                cls.model_validate({
                    "case_id": "non-utf8-output",
                    c.HandlerMode.COMMAND: ("sh", "-c", "printf '\\377\\376'"),
                    "error_has": "non-UTF-8",
                    "expect_success": False,
                }),
                cls.model_validate({
                    "case_id": "timeout",
                    c.HandlerMode.COMMAND: ("sleep", "10"),
                    "expect_success": True,
                    "timed_out": True,
                    "timeout": 1,
                }),
                cls.model_validate({
                    "case_id": "invalid-command",
                    c.HandlerMode.COMMAND: ("nonexistent_command_xyz",),
                    "error_has": "executable not found on PATH",
                    "expect_success": False,
                }),
            )

        @classmethod
        def output_cases(cls) -> tuple[Self, ...]:
            """Cases shared by run and capture.

            Returns:
                The resulting ``tuple[Self, ...],``.

            """
            return (
                cls.model_validate({
                    "case_id": "success",
                    c.HandlerMode.COMMAND: ("echo", "hello"),
                    "expected": "hello",
                    "stdout_has": "hello",
                }),
                cls.model_validate({
                    "case_id": "input-str",
                    c.HandlerMode.COMMAND: ("cat",),
                    "expected": "piped-through-facade",
                    "input_data": "piped-through-facade",
                    "stdout_has": "piped-through-facade",
                }),
                cls.model_validate({
                    "case_id": "cwd",
                    c.HandlerMode.COMMAND: ("pwd",),
                    "use_tmp_path": True,
                }),
                cls.model_validate({
                    "case_id": "env",
                    c.HandlerMode.COMMAND: ("sh", "-c", "echo $TEST_VAR"),
                    "env": {"TEST_VAR": "test_value"},
                    "expected": "test_value",
                    "stdout_has": "test_value",
                }),
                cls.model_validate({
                    "case_id": "nonzero-failure",
                    c.HandlerMode.COMMAND: ("sh", "-c", "exit 1"),
                    "error_has": "failed",
                    "expect_success": False,
                }),
                cls.model_validate({
                    "case_id": "timeout",
                    c.HandlerMode.COMMAND: ("sleep", "10"),
                    "expect_success": False,
                    "error_has": "timed_out=True",
                    "timed_out": True,
                    "timeout": 1,
                }),
            )


__all__: list[str] = ["TestsFlextCliModelsRuntime"]
