"""Behavioral tests for the FLEXT CLI service base through the public facade.

Exercises the OBSERVABLE public contract of the ``cli`` facade
(``flext_cli.api.FlextCli``): the canonical settings singleton contract,
fresh-instance creation via ``clone``, and the public ``u.Cli`` settings
structure diagnostics and snapshot operations.

Modules tested: flext_cli.api (public ``cli`` facade)
Scope: Public base-service behavior — no private attributes, no internal spies.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from pathlib import Path

import flext_infra
import pytest

import flext_cli
import tests
from flext_cli import FlextCli
from tests import u


class TestsFlextCliBase:
    """Verify base-service public guarantees through the CLI facade."""

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def facade() -> FlextCli:
        """Return a fresh instance of the public CLI facade type.

        Returns:
            A fresh instance of the public CLI facade type.

        """
        return type(flext_cli.cli)()

    @staticmethod
    def test_canonical_settings_satisfies_cli_protocol() -> None:
        """The canonical ``settings`` singleton satisfies the Cli settings protocol."""
        resolved_settings = tests.tm.not_none(flext_cli.settings)
        tests.tm.that(resolved_settings, is_=tests.p.Cli.Settings)

    @staticmethod
    def test_settings_property_is_stable_within_instance(
        facade: FlextCli,
    ) -> None:
        """Repeated `settings` reads return the same singleton (idempotent access)."""
        first = facade.settings
        second = facade.settings
        tests.tm.ok(first is second)

    @staticmethod
    def test_settings_singleton_shared_across_instances() -> None:
        """Two independent facades observe the same shared settings singleton."""
        service1 = type(flext_cli.cli)()
        service2 = type(flext_cli.cli)()
        tests.tm.ok(service1.settings is service2.settings)

    @staticmethod
    def test_clone_returns_fresh_typed_instances() -> None:
        """``clone`` is the factory: each call yields a distinct typed instance."""
        first = flext_cli.settings.clone()
        second = flext_cli.settings.clone()
        tests.tm.that(first, is_=tests.p.Cli.Settings)
        tests.tm.that(second, is_=tests.p.Cli.Settings)
        tests.tm.ok(first is not second)
        tests.tm.ok(first is not flext_cli.settings)

    @staticmethod
    def test_settings_structure_reports_current_paths() -> None:
        """Structure diagnostics describe the configured paths as they exist."""
        base = flext_cli.settings.config_dir
        diagnostics = u.Cli.validate_settings_structure()
        symbol = (
            tests.c.Cli.SYMBOL_SUCCESS_MARK
            if base.exists()
            else tests.c.Cli.SYMBOL_FAILURE_MARK
        )
        state = "exists" if base.exists() else "missing"
        tests.tm.that(diagnostics[0], eq=f"{symbol} Settings directory {state}")
        tests.tm.that(len(diagnostics), eq=1 + len(tests.c.Cli.STANDARD_SUBDIRS))
        for diagnostic, subdir in zip(
            diagnostics[1:],
            tests.c.Cli.STANDARD_SUBDIRS,
            strict=True,
        ):
            exists = (base / subdir).exists()
            template = (
                tests.c.Cli.MSG_SUBDIR_EXISTS
                if exists
                else tests.c.Cli.MSG_SUBDIR_MISSING
            )
            symbol = (
                tests.c.Cli.SYMBOL_SUCCESS_MARK
                if exists
                else tests.c.Cli.SYMBOL_FAILURE_MARK
            )
            tests.tm.that(diagnostic, eq=template.format(symbol=symbol, subdir=subdir))

    @staticmethod
    def test_settings_snapshot_exposes_public_state() -> None:
        """The public snapshot model exposes the current settings state."""
        snapshot = u.Cli.settings_snapshot_model()
        dumped = snapshot.model_dump()
        tests.tm.that(
            set(dumped)
            >= {
                "settings_dir",
                "settings_exists",
                "settings_readable",
                "settings_writable",
                "timestamp",
            },
            eq=True,
        )
        tests.tm.that(snapshot.settings_exists, is_=bool)
        tests.tm.that(snapshot.settings_dir, is_=str)
        tests.tm.that(snapshot.settings_dir, empty=False)

    @staticmethod
    def test_settings_directory_follows_xdg_config_home(
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """The settings directory resolves under ``$XDG_CONFIG_HOME``."""
        monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
        snapshot = u.Cli.settings_snapshot_model()
        tests.tm.that(Path(snapshot.settings_dir).parent, eq=tmp_path)
        tests.tm.that(snapshot.settings_dir, eq=str(flext_cli.settings.config_dir))

    @staticmethod
    def test_snapshot_directory_matches_configured_path() -> None:
        """The snapshot identifies the canonical configured settings directory."""
        snapshot = u.Cli.settings_snapshot_model()
        directory = flext_cli.settings.config_dir
        tests.tm.that(snapshot.settings_dir, eq=str(directory))
        tests.tm.that(snapshot.settings_exists, eq=directory.exists())
