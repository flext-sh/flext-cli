"""Behavioral tests for the shared ``u.Cli.publish_file_changes`` owner.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from flext_infra import FlextInfraTestRunner

from tests import FlextCliSettings, m, t, tm, u

if TYPE_CHECKING:
    from tests import p


class TestsFlextCliFileChanges:
    """Observe publication through the public ``u.Cli``/``m.Cli`` surface."""

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.parametrize("level", ["INFO", "DEBUG"])
    def test_publication_diagnostics_use_elected_logging(
        tmp_path: Path,
        capsys: t.Tests.CaptureFixture[str],
        level: str,
        preserve_logging: None,
    ) -> None:
        """Publication preserves stdout and emits DEBUG only when elected."""
        _ = preserve_logging
        u.configure_structlog(
            runtime_settings=u.logging_settings().clone(
                log_level=level, async_logging=False
            ),
            settings=m.StructlogOptions(async_logging=False),
        )
        target = tmp_path / "output.txt"
        change = TestsFlextCliFileChanges._change(target, b"published")
        tm.ok(u.Cli.publish_file_changes([change], lock_path=tmp_path / ".lock"))
        captured = capsys.readouterr()
        tm.that(captured.out, eq="")
        if level == "DEBUG":
            tm.that("file_changes: verify" in captured.err, eq=True)
            tm.that("file_changes: publish" in captured.err, eq=True)
            tm.that(f"path={target}" in captured.err, eq=True)
            tm.that("desired_bytes=9" in captured.err, eq=True)
        else:
            tm.that(captured.err, eq="")
        tm.that(target.read_bytes(), eq=b"published")

    @staticmethod
    def _change(path: Path, content: bytes | None) -> p.Cli.FileChange:
        return m.Cli.FileChange(
            path=path,
            before=tm.ok(u.Cli.atomic_read_binary_file_state(path)),
            desired_content=content,
            desired_mode=None if content is None else 0o644,
        )

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.parametrize("durable", [True, False])
    def test_create_replace_skip_and_delete(tmp_path: Path, *, durable: bool) -> None:
        """Both declared durabilities publish, skip and delete the same bytes."""
        FlextCliSettings.update_global(cli_publish_durable=durable)
        try:
            lock = tmp_path / ".lock"
            target = tmp_path / "nested" / "file.txt"
            change = TestsFlextCliFileChanges._change
            publish = u.Cli.publish_file_changes
            tm.that(
                tm.ok(publish([change(target, b"one")], lock_path=lock)),
                eq=(target,),
            )
            tm.that(target.read_bytes(), eq=b"one")
            tm.ok(publish([change(target, b"two")], lock_path=lock))
            tm.that(target.read_bytes(), eq=b"two")
            tm.that(
                tm.ok(publish([change(target, b"two")], lock_path=lock)),
                eq=(),
            )
            tm.ok(publish([change(target, None)], lock_path=lock))
            tm.that(target.exists(), eq=False)
        finally:
            FlextCliSettings.reset_for_testing()

    @staticmethod
    def test_stale_observation_fails_before_any_effect(tmp_path: Path) -> None:
        """A destination changed after planning blocks the whole batch."""
        lock = tmp_path / ".lock"
        first = tmp_path / "first.txt"
        second = tmp_path / "second.txt"
        second.write_bytes(b"planned")
        change = TestsFlextCliFileChanges._change
        batch = [change(first, b"new"), change(second, b"replacement")]
        second.write_bytes(b"foreign")
        tm.fail(u.Cli.publish_file_changes(batch, lock_path=lock))
        tm.that(first.exists(), eq=False)
        tm.that(second.read_bytes(), eq=b"foreign")
