"""Public contract coverage tests for the flext-cli facade and models.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import tests
from tests import t

if TYPE_CHECKING:
    from tests import p


if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextCliPublicContractsCoverageModels:
    """Covers public CLI model contracts."""

    @staticmethod
    def test_public_model_contracts_cover_cli_shapes(tmp_path: Path) -> None:
        """Verify that public model contracts cover cli shapes."""
        output = tests.m.Cli.CommandOutput(
            stdout="out",
            stderr="err",
            outcome=tests.m.Cli.ProcessOutcome(
                raw_return_code=tests.c.Cli.EXIT_CODE_SUCCESS,
                timed_out=False,
                forwarded_signal=None,
            ),
            duration=0.25,
        )
        display = tests.m.Cli.DisplayData(
            data={"name": "flext", tests.c.Aggregation.COUNT: 1}
        )
        loaded = tests.m.Cli.LoadedConfig(content={"debug": True})
        normalized = tests.m.Cli.CliNormalizedJson({"name": "flext"})
        summary = tests.m.Cli.SuccessSummaryDetails({"status": "ok"})
        prompt_state = tests.m.Cli.PromptRuntimeState(quiet=True)
        auth = tests.m.Cli.AuthCredentialsPayload(token=tests.c.Tests.AUTH_VALUE_SAMPLE)
        environment = tests.m.Cli.ProcessEnvironmentSpec(
            base_env={"KEEP": tests.c.ParserBooleanToken.ONE, "DROP": "2"},
            overrides={"ADD": "3"},
            remove_keys=("DROP",),
        )
        entry = tests.m.Cli.CommandEntryModel(
            name="inspect",
            handler=lambda: tests.r[t.JsonPayload].ok(value=True),
        )

        def route_handler(_params: p.Tests.SampleInput) -> p.Result[t.JsonPayload]:
            return tests.r[t.JsonPayload].ok(tests.m.Tests.SampleOutput(message="ok"))

        route = tests.m.Cli.ResultCommandRoute(
            name="inspect",
            help_text="Inspect data",
            model_cls=tests.m.Tests.SampleInput,
            handler=route_handler,
        )
        table = tests.m.Cli.TableConfig(table_format=tests.c.Cli.TabularFormat.TABLE)
        snapshot = tests.m.Cli.SettingsSnapshot(
            settings_dir=str(tmp_path),
            settings_exists=True,
            settings_readable=True,
        )
        option = tests.m.Cli.OptionMetadata(help="Show help", short="h", default=True)
        write_options = tests.m.Cli.JsonWriteOptions(
            indent=4,
            sort_keys=True,
            ensure_ascii=True,
        )

        tests.tm.that(output.stdout, eq="out")
        tests.tm.that(
            abs(output.duration - 0.25) < tests.c.Tests.COMMAND_DURATION_TOLERANCE,
            eq=True,
        )
        expected_display: t.JsonMapping = {
            "name": "flext",
            tests.c.Aggregation.COUNT: 1,
        }
        tests.tm.that(display.model_dump(), eq=expected_display)
        tests.tm.that(loaded.content, eq={"debug": True})
        tests.tm.that(normalized.model_dump(), eq={"name": "flext"})
        tests.tm.that(
            tests.m.Cli.NormalizedJsonList(value={"ok": True}).resolved, eq={"ok": True}
        )
        tests.tm.that(
            tests.m.Cli.NormalizedJsonList(
                value="plain-text",
                default={"fallback": tests.c.ParserBooleanToken.YES},
            ).resolved,
            eq={"fallback": tests.c.ParserBooleanToken.YES},
        )
        tests.tm.that(summary.root, eq={"status": "ok"})
        tests.tm.ok(prompt_state.interactive)
        tests.tm.ok(prompt_state.quiet)
        tests.tm.that(auth.token, eq=tests.c.Tests.AUTH_VALUE_SAMPLE)
        tests.tm.that(
            environment.resolve(),
            eq={"KEEP": tests.c.ParserBooleanToken.ONE, "ADD": "3"},
        )
        tests.tm.that(
            environment.resolved,
            eq={"KEEP": tests.c.ParserBooleanToken.ONE, "ADD": "3"},
        )
        tests.tm.that(entry.name, eq="inspect")
        tests.tm.that(route.success_type, eq=tests.c.Cli.MessageTypes.SUCCESS)
        tests.tm.that(table.table_backend_format, eq=tests.c.Cli.TabularFormat.SIMPLE)
        tests.tm.ok(snapshot.settings_exists)
        tests.tm.that(option.default, eq=True)
        tests.tm.that(
            tests.u.resolve_logging_settings(log_level=" debug ").log_level,
            eq=tests.c.LogLevel.DEBUG,
        )
        tests.tm.that(write_options.indent, eq=4)
        tests.tm.ok(write_options.sort_keys)
        tests.tm.ok(write_options.ensure_ascii)


__all__: list[str] = ["TestsFlextCliPublicContractsCoverageModels"]
