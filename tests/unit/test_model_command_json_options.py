"""Behavioral tests for JSON-carried options of ``cli.model_command``.

A model field without a native CLI form (a mapping, a nested model, or a
collection of them) is exposed as one option carrying JSON text that Pydantic
validates into the field's declared type. Every assertion registers the
generated command in a real app and observes it through ``u.Tests.invoke_app`` or
``cli.execute_app``; nothing is patched or introspected.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

import pytest

import flext_cli
import tests
from tests import m, t

if TYPE_CHECKING:
    from tests import p


class TestsFlextCliModelCommandJsonOptions:
    """Mapping and nested-model fields travel as validated JSON options."""

    class MappingModel(m.BaseModel):
        """Request whose only field is a required mapping."""

        labels: dict[str, int]

    class NestedModel(m.BaseModel):
        """Request carrying a nested model and a sequence of nested models."""

        prefs: m.Tests.UserPreferences
        others: list[m.Tests.UserPreferences] = m.Field(default_factory=list)

    class JsonDefaultsModel(m.BaseModel):
        """Request whose JSON options all carry defaults."""

        labels: Mapping[str, int] = m.Field(
            default_factory=lambda: {"seed": 1},
            description="Label weights.",
        )
        prefs: m.Tests.UserPreferences = m.Field(
            default_factory=lambda: m.Tests.UserPreferences(
                theme="light",
                notifications=False,
            ),
        )

    class OptionalSequenceModel(m.BaseModel):
        """Request whose optional string sequence is a repeated option."""

        projects: Sequence[str] | None = None

    @staticmethod
    def _app[M: t.Cli.ModelLike](
        model_cls: t.ModelClass[M],
        received: list[M],
        *,
        settings: t.Cli.ModelLike | None = None,
    ) -> p.Cli.Application:
        """Register the model command in a real app that records its input.

        Returns:
            The resulting ``p.Cli.Application``.

        """

        def _capture(params: M) -> bool:
            received.append(params)
            return True

        app = flext_cli.cli.create_app_with_common_params(
            name="json-app", help_text="JSON app"
        )
        flext_cli.cli.register_command(
            app,
            name="run",
            help_text="Run",
            command=flext_cli.cli.model_command(model_cls, _capture, settings=settings),
        )
        return app

    def _invoke[M: t.Cli.ModelLike](
        self,
        model_cls: t.ModelClass[M],
        args: Sequence[str],
        *,
        settings: t.Cli.ModelLike | None = None,
    ) -> tuple[p.Cli.CommandOutput, list[M]]:
        received: list[M] = []
        app = self._app(model_cls, received, settings=settings)
        invocation = tests.u.Tests.invoke_app(app, args=["run", *args])
        tests.tm.ok(invocation)
        return invocation.value, received

    @staticmethod
    def _json(
        value: t.JsonMapping | t.Cli.ModelLike | Sequence[t.Cli.ModelLike],
    ) -> str:
        return tests.u.to_json(value).decode()

    def test_mapping_option_json_reaches_model(self) -> None:
        """A JSON object passed to a mapping option is the model's mapping."""
        expected = self.MappingModel(labels={"alpha": 1, "beta": 2})
        invocation, received = self._invoke(
            self.MappingModel,
            ["--labels", self._json(expected.labels)],
        )
        tests.tm.ok(tests.u.Cli.process_succeeded(invocation.outcome))
        tests.tm.that(received, eq=[expected])

    def test_nested_model_options_json_reach_model(self) -> None:
        """Nested models and their sequences validate from JSON options."""
        others = [m.Tests.UserPreferences(theme="solar", notifications=False)]
        prefs = m.Tests.UserPreferences(theme="dark", notifications=True)
        expected = self.NestedModel(prefs=prefs, others=others)
        invocation, received = self._invoke(
            self.NestedModel,
            [
                "--prefs",
                self._json(prefs),
                "--others",
                self._json(others),
            ],
        )
        tests.tm.ok(tests.u.Cli.process_succeeded(invocation.outcome))
        tests.tm.that(received, eq=[expected])

    def test_omitted_json_options_deliver_model_defaults(self) -> None:
        """Omitted JSON options deliver the model's own defaults."""
        invocation, received = self._invoke(self.JsonDefaultsModel, [])
        tests.tm.ok(tests.u.Cli.process_succeeded(invocation.outcome))
        tests.tm.that(received, eq=[self.JsonDefaultsModel()])

    def test_omitted_json_options_take_settings_values(self) -> None:
        """A settings model seeds omitted JSON options with its values."""
        settings = self.JsonDefaultsModel(
            labels={"from-settings": 7},
            prefs=m.Tests.UserPreferences(theme="settings", notifications=True),
        )
        invocation, received = self._invoke(
            self.JsonDefaultsModel,
            [],
            settings=settings,
        )
        tests.tm.ok(tests.u.Cli.process_succeeded(invocation.outcome))
        tests.tm.that(received, eq=[settings])

    @pytest.mark.parametrize(
        ("raw", "error_type"),
        [("{not json", "json_invalid"), ('{"alpha": "one"}', "int_parsing")],
    )
    def test_invalid_json_option_fails_loud_with_cause(
        self,
        raw: str,
        error_type: str,
    ) -> None:
        """Malformed JSON or a schema mismatch fails before the handler runs."""
        invocation, received = self._invoke(self.MappingModel, ["--labels", raw])
        tests.tm.fail(tests.u.Cli.process_succeeded(invocation.outcome))
        tests.tm.that(received, empty=True)

        executed: list[TestsFlextCliModelCommandJsonOptions.MappingModel] = []
        app = self._app(self.MappingModel, executed)
        result = flext_cli.cli.execute_app(
            app, prog_name="json-app", args=["run", "--labels", raw]
        )
        tests.tm.fail(result, has=error_type)
        tests.tm.that(executed, empty=True)

    def test_help_renders_json_options(self) -> None:
        """Help renders every JSON option with the JSON format marker."""
        invocation, received = self._invoke(self.JsonDefaultsModel, ["--help"])
        tests.tm.ok(tests.u.Cli.process_succeeded(invocation.outcome))
        tests.tm.that(invocation.stdout, has=["--labels", "--prefs"])
        tests.tm.that(invocation.stdout, has=tests.c.Cli.CLI_JSON_OPTION_METAVAR)
        tests.tm.that(received, empty=True)

    def test_optional_sequence_option_accepts_single_value(self) -> None:
        """An optional string sequence given once validates as a one-item sequence."""
        invocation, received = self._invoke(
            self.OptionalSequenceModel, ["--projects", "."]
        )
        tests.tm.ok(tests.u.Cli.process_succeeded(invocation.outcome))
        tests.tm.that(received, eq=[self.OptionalSequenceModel(projects=["."])])

    def test_optional_sequence_option_repeats(self) -> None:
        """An optional string sequence collects every repeated value in order."""
        invocation, received = self._invoke(
            self.OptionalSequenceModel, ["--projects", "a", "--projects", "b"]
        )
        tests.tm.ok(tests.u.Cli.process_succeeded(invocation.outcome))
        tests.tm.that(received, eq=[self.OptionalSequenceModel(projects=["a", "b"])])
