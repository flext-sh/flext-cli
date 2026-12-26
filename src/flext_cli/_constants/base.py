"""FLEXT CLI base constants.

Owns every fixed compiled ``re.Pattern`` for the CLI domain. Consumer modules
import the pre-compiled ``*_REGEXES`` constants directly; runtime-supplied
regex construction must not live on this constants surface.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import re
from types import MappingProxyType
from typing import TYPE_CHECKING

from flext_core import c

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from typing import ClassVar, LiteralString

    from flext_core import t


class FlextCliConstantsBase:
    """Base CLI constants for metadata, paths, symbols, and static values."""

    ENCODING_DEFAULT: ClassVar[str] = "utf-8"
    STANDARD_STREAM: ClassVar[str] = "-"
    JSON_INVALID: ClassVar[str] = "json_invalid"
    ERR_REPORT_JSON: ClassVar[str] = "report: invalid JSON: {error}"
    REPORT_PARSE_MIGRATION: ClassVar[LiteralString] = (
        "compat: flext_cli.report.parse -> m.Cli.DataReportRequest.model_validate; "
        "fix: m.Cli.DataReportRequest.model_validate(payload)"
    )
    REPORT_RENDER_MIGRATION: ClassVar[LiteralString] = (
        "compat: flext_cli.report.render -> u.Cli.report_render; "
        "fix: u.Cli.report_render(m.Cli.DataReportRequest.model_validate(payload))"
    )
    CLI_GLOBAL_PARAM_FIELDS: ClassVar[tuple[str, ...]] = (
        "debug",
        "trace",
        "verbose",
        "quiet",
        "log_level",
    )

    # Suffix→output-format owner (files helpers consume it through ``c.Cli``).
    FORMAT_BY_SUFFIX: ClassVar[Mapping[str, str]] = MappingProxyType({
        ".json": "json",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".csv": "csv",
        ".txt": "text",
        ".log": "text",
    })
    # NOTE (multi-agent): process finalization is owned once by ``c.Cli`` so
    # adapters and consumers cannot drift into local magic exit codes/messages.
    EXIT_CODE_SUCCESS: ClassVar[int] = 0
    EXIT_CODE_FAILURE: ClassVar[int] = 1
    EXIT_CODE_USAGE: ClassVar[int] = 2
    # A report value is one rendered line: reject every str.splitlines() break so
    # a title, header, cell or verdict cannot forge another table row.
    SINGLE_LINE_PATTERN: ClassVar[str] = r"^[^\n\x0b\x0c\r\x1c-\x1e\x85\u2028\u2029]*$"
    # Model command routes: the injected Typer context parameter and the click
    # parameter source that marks an option Typer filled from its default.
    MODEL_COMMAND_CONTEXT_PARAMETER: ClassVar[str] = "flext_cli_context"
    PARAMETER_SOURCE_DEFAULT: ClassVar[str] = "DEFAULT"
    STDOUT_DESCRIPTOR: ClassVar[int] = 1
    STDERR_DESCRIPTOR: ClassVar[int] = 2
    PROCESS_TIMEOUT_EXIT_CODE: ClassVar[int] = 124
    # POSIX shell convention: a process ended by signal N exits with 128 + N.
    SIGNAL_EXIT_OFFSET: ClassVar[int] = 128
    # A command builds large graphs and exits, so the interpreter's default
    # threshold spends more time scanning live objects than the command works.
    # Parsing 1553 modules: 706 collections and 5.8 s by default, 2.9 s here;
    # a higher threshold gains nothing.
    PROCESS_GC_THRESHOLD: ClassVar[tuple[int, int, int]] = (50_000, 10, 10)
    ERROR_CODE_PROCESS_EXIT: ClassVar[str] = "E_PROCESS_EXIT"
    ERROR_CODE_EXECUTABLE_NOT_FOUND: ClassVar[str] = "E_EXECUTABLE_NOT_FOUND"

    # Bound of the per-process (program, PATH) -> absolute executable memo.
    EXECUTABLE_CACHE_MAX_ENTRIES: ClassVar[int] = 256
    # ``error_data`` keys of a failed ``u.Cli.run``: the typed process outcome
    # travels with the failure, so callers never parse the message text.
    PROCESS_EXIT_CODE_KEY: ClassVar[str] = "exit_code"
    PROCESS_TIMED_OUT_KEY: ClassVar[str] = "timed_out"
    PROCESS_FORWARDED_SIGNAL_KEY: ClassVar[str] = "forwarded_signal"
    OP_EXECUTE_APPLICATION: ClassVar[str] = "execute CLI application"
    ERR_EXIT_WITH_CODE: ClassVar[str] = "CLI exited with code {exit_code}"

    # Pipeline retries fail loud by default; the bound prevents accidental
    # exponential fan-out when a caller declares a retry policy.
    PIPELINE_DEFAULT_RETRY: ClassVar[int] = 0
    PIPELINE_MAX_RETRY: ClassVar[int] = 3

    AUTH_CREDENTIAL_FILE_NAME: ClassVar[str] = "auth_token.json"
    AUTH_TOKEN_BYTES: ClassVar[int] = 32
    AUTH_CREDENTIAL_LABELS: ClassVar[tuple[str, str]] = ("Username", "Password")

    DICT_KEY_STATUS: ClassVar[str] = "status"
    DICT_KEY_COMMAND: ClassVar[str] = c.HandlerType.COMMAND
    DICT_KEY_MESSAGE: ClassVar[str] = "message"
    DICT_KEY_APP_NAME: ClassVar[str] = "app_name"
    DICT_KEY_INITIALIZED: ClassVar[str] = "initialized"
    DICT_KEY_COMMANDS_COUNT: ClassVar[str] = "commands_count"
    DICT_KEY_COMMANDS: ClassVar[str] = "commands"
    DICT_KEY_NAME: ClassVar[str] = "name"
    DICT_KEY_SERVICE: ClassVar[str] = "service"
    DICT_KEY_LOGIN_FIELD: ClassVar[str] = "token"
    DICT_KEY_USERNAME: ClassVar[str] = "username"
    DICT_KEY_LOGIN_VALUE: ClassVar[str] = "password"
    DICT_KEY_RULES: ClassVar[str] = "rules"
    DICT_KEY_RULE_ID: ClassVar[str] = "id"
    DICT_KEY_ENABLED: ClassVar[str] = "enabled"
    DICT_KEY_ACTION: ClassVar[str] = "action"
    DICT_KEY_CHECK: ClassVar[str] = "check"

    MSG_NO_ARGS: ClassVar[str] = "No args"

    RULES_REGISTRY_FILENAME: ClassVar[str] = "engine-registry.yml"
    RULES_DIR_NAME: ClassVar[str] = "rules"
    RULES_ACTION_KEY: ClassVar[str] = "fix_action"

    SUBDIR_CACHE: ClassVar[str] = "cache"
    SUBDIR_LOGS: ClassVar[str] = "logs"
    STANDARD_SUBDIRS: ClassVar[Sequence[str]] = (SUBDIR_CACHE, SUBDIR_LOGS)

    SYMBOL_SUCCESS_MARK: ClassVar[str] = "✓"
    SYMBOL_FAILURE_MARK: ClassVar[str] = "✗"

    FILE_NOT_FOUND_PATTERN_ORDER: ClassVar[tuple[str, ...]] = (
        "no such file",
        "not found",
        "does not exist",
        "errno 2",
        "cannot open",
    )
    CLI_USAGE_ERROR_PATTERN_ORDER: ClassVar[tuple[str, ...]] = (
        "no such option",
        "no such command",
        "missing option",
        "missing argument",
        "got unexpected extra argument",
        "unrecognized arguments",
        "cli exited with code 2",
    )
    FILE_NOT_FOUND_REGEXES: ClassVar[tuple[t.RegexPattern, ...]] = tuple(
        re.compile(pattern, flags=re.IGNORECASE)
        for pattern in FILE_NOT_FOUND_PATTERN_ORDER
    )
    CLI_USAGE_ERROR_REGEXES: ClassVar[tuple[t.RegexPattern, ...]] = tuple(
        re.compile(pattern, flags=re.IGNORECASE)
        for pattern in CLI_USAGE_ERROR_PATTERN_ORDER
    )


__all__: list[str] = ["FlextCliConstantsBase"]
