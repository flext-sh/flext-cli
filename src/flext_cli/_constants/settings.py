"""FLEXT CLI configuration and registry constants.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from types import MappingProxyType
from typing import TYPE_CHECKING

from flext_core import c

from flext_cli._constants import FlextCliConstantsEnums

if TYPE_CHECKING:
    from collections.abc import Mapping
    from typing import ClassVar

    from flext_core import t


class FlextCliConstantsSettings:
    """CLI defaults, messages, registries, and output configuration.

    A plain constants namespace: class attributes resolve through the MRO of
    ``c.Cli``. It is not a settings model, so it carries no ``BaseSettings``
    lineage and ENFORCE-042 does not target it.
    """

    OUTPUT_FORMATS: ClassVar[Sequence[str]] = tuple(
        output_format.value for output_format in FlextCliConstantsEnums.OutputFormats
    )
    LOG_LEVELS: ClassVar[Sequence[str]] = tuple(item.value for item in c.LogLevel)
    MESSAGE_TYPES: ClassVar[Sequence[str]] = tuple(
        item.value for item in FlextCliConstantsEnums.MessageTypes
    )

    CLI_PROCESS_HEARTBEAT_MESSAGE: ClassVar[str] = "flext-cli: process still running"
    CLI_PROCESS_HEARTBEAT_MAX_SECONDS: ClassVar[float] = 60.0
    # Smallest positive one-shot interval: setitimer treats zero as disarm.
    PROCESS_DEADLINE_EXPIRE_NOW_SECONDS: ClassVar[float] = 1e-6
    # A signal handler only records its signal; waiters and the deferred
    # dispatcher observe it within this bound, so no handler ever takes a lock.
    PROCESS_WAKE_POLL_SECONDS: ClassVar[float] = 0.1
    # Bound on draining a reaped child's output pipes: bytes readable within it
    # are kept; a pipe still held open by an escaped descendant is released.
    PROCESS_DRAIN_GRACE_SECONDS: ClassVar[float] = 1.0
    ENV_DEFAULT_CI: ClassVar[bool] = False
    ENV_VAR_HOME: ClassVar[str] = "HOME"
    ENV_VAR_CI: ClassVar[str] = "CI"
    ENV_VAR_PYTEST_CURRENT_TEST: ClassVar[str] = "PYTEST_CURRENT_TEST"
    ENV_VAR_SHELL_COMMAND: ClassVar[str] = "_"

    FLEXT_CLI: ClassVar[str] = "flext-cli"
    CLI_VERSION: ClassVar[str] = "2.0.0"
    OPTIONAL_UNION_ARG_COUNT: ClassVar[int] = 2
    CLI_JSON_OPTION_METAVAR: ClassVar[str] = "JSON"
    CLI_JSON_OPTION_HELP: ClassVar[str] = (
        "Format: JSON text, validated into the option's declared type."
    )
    CLI_PARAM_SHORT_FLAG_VERBOSE: ClassVar[str] = "v"
    CLI_PARAM_SHORT_FLAG_QUIET: ClassVar[str] = "q"
    CLI_PARAM_SHORT_FLAG_DEBUG: ClassVar[str] = "d"
    CLI_PARAM_SHORT_FLAG_TRACE: ClassVar[str] = "t"
    CLI_PARAM_SHORT_FLAG_LOG_LEVEL: ClassVar[str] = "L"
    CLI_PARAM_SHORT_FLAG_OUTPUT_FORMAT: ClassVar[str] = "o"
    CLI_PARAM_SHORT_FLAG_CONFIG_FILE: ClassVar[str] = "c"
    CLI_PARAM_PRIORITY_VERBOSE: ClassVar[int] = 1
    CLI_PARAM_PRIORITY_QUIET: ClassVar[int] = 2
    CLI_PARAM_PRIORITY_DEBUG: ClassVar[int] = 3
    CLI_PARAM_PRIORITY_TRACE: ClassVar[int] = 4
    CLI_PARAM_PRIORITY_LOG_LEVEL: ClassVar[int] = 5
    CLI_PARAM_PRIORITY_LOG_FORMAT: ClassVar[int] = 6
    CLI_PARAM_PRIORITY_OUTPUT_FORMAT: ClassVar[int] = 7
    CLI_PARAM_PRIORITY_NO_COLOR: ClassVar[int] = 8
    CLI_PARAM_PRIORITY_CONFIG_FILE: ClassVar[int] = 9
    CLI_PARAM_KEY_SHORT: ClassVar[str] = "short"
    CLI_PARAM_KEY_DEFAULT: ClassVar[str] = "default"
    CLI_PARAM_KEY_PRIORITY: ClassVar[str] = "priority"
    CLI_PARAM_KEY_CHOICES: ClassVar[str] = "choices"
    CLI_PARAM_KEY_CASE_SENSITIVE: ClassVar[str] = "case_sensitive"
    CLI_PARAM_KEY_FIELD_NAME_OVERRIDE: ClassVar[str] = "field_name_override"
    CLI_PARAM_LOG_FORMAT_OVERRIDE: ClassVar[str] = "log-format"
    CLI_PARAM_CASE_INSENSITIVE: ClassVar[bool] = False
    CLI_VALID_LOG_FORMATS: ClassVar[Sequence[str]] = tuple(
        item.value for item in FlextCliConstantsEnums.LogVerbosity
    )

    COMMANDS_DEFAULT_NAME: ClassVar[str] = "flext"
    COMMANDS_DEFAULT_DESCRIPTION: ClassVar[str] = "FLEXT CLI"

    CLI_PARAM_REGISTRY: ClassVar[
        Mapping[str, Mapping[str, t.Scalar | Sequence[str]]]
    ] = MappingProxyType({
        "verbose": {
            CLI_PARAM_KEY_SHORT: CLI_PARAM_SHORT_FLAG_VERBOSE,
            CLI_PARAM_KEY_PRIORITY: CLI_PARAM_PRIORITY_VERBOSE,
        },
        "quiet": {
            CLI_PARAM_KEY_SHORT: CLI_PARAM_SHORT_FLAG_QUIET,
            CLI_PARAM_KEY_PRIORITY: CLI_PARAM_PRIORITY_QUIET,
        },
        "debug": {
            CLI_PARAM_KEY_SHORT: CLI_PARAM_SHORT_FLAG_DEBUG,
            CLI_PARAM_KEY_PRIORITY: CLI_PARAM_PRIORITY_DEBUG,
        },
        "trace": {
            CLI_PARAM_KEY_SHORT: CLI_PARAM_SHORT_FLAG_TRACE,
            CLI_PARAM_KEY_PRIORITY: CLI_PARAM_PRIORITY_TRACE,
        },
        "log_level": {
            CLI_PARAM_KEY_SHORT: CLI_PARAM_SHORT_FLAG_LOG_LEVEL,
            CLI_PARAM_KEY_PRIORITY: CLI_PARAM_PRIORITY_LOG_LEVEL,
            CLI_PARAM_KEY_CHOICES: LOG_LEVELS,
            CLI_PARAM_KEY_CASE_SENSITIVE: CLI_PARAM_CASE_INSENSITIVE,
        },
        "log_verbosity": {
            CLI_PARAM_KEY_PRIORITY: CLI_PARAM_PRIORITY_LOG_FORMAT,
            CLI_PARAM_KEY_CHOICES: LOG_LEVELS,
            CLI_PARAM_KEY_CASE_SENSITIVE: CLI_PARAM_CASE_INSENSITIVE,
            CLI_PARAM_KEY_FIELD_NAME_OVERRIDE: CLI_PARAM_LOG_FORMAT_OVERRIDE,
        },
        "output_format": {
            CLI_PARAM_KEY_SHORT: CLI_PARAM_SHORT_FLAG_OUTPUT_FORMAT,
            CLI_PARAM_KEY_PRIORITY: CLI_PARAM_PRIORITY_OUTPUT_FORMAT,
            CLI_PARAM_KEY_CHOICES: list(OUTPUT_FORMATS),
            CLI_PARAM_KEY_CASE_SENSITIVE: CLI_PARAM_CASE_INSENSITIVE,
        },
        "no_color": {CLI_PARAM_KEY_PRIORITY: CLI_PARAM_PRIORITY_NO_COLOR},
        "config_file": {
            CLI_PARAM_KEY_SHORT: CLI_PARAM_SHORT_FLAG_CONFIG_FILE,
            CLI_PARAM_KEY_PRIORITY: CLI_PARAM_PRIORITY_CONFIG_FILE,
        },
    })


__all__: Sequence[str] = ("FlextCliConstantsSettings",)
