"""Behavioral tests for the shared ``u.Cli.publish_file_changes`` owner.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import flext_infra

import tests

if TYPE_CHECKING:
    from tests import p


class TestsFlextCliFileChanges:
    """Observe publication through the public ``u.Cli``/``m.Cli`` surface."""

    @staticmethod
    def _change(path: Path, content: bytes | None) -> p.Cli.FileChange:
        return tests.m.Cli.FileChange(
            path=path,
            before=tests.tm.ok(tests.u.Cli.atomic_read_binary_file_state(path)),
            desired_content=content,
            desired_mode=None if content is None else 0o644,
        )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize("durable", [True, False])
    def test_create_replace_skip_and_delete(tmp_path: Path, *, durable: bool) -> None:
        """Both declared durabilities publish, skip and delete the same bytes."""
        tests.FlextCliSettings.update_global(cli_publish_durable=durable)
        try:
            lock = tmp_path / ".lock"
            target = tmp_path / "nested" / "file.txt"
            change = TestsFlextCliFileChanges._change
            publish = tests.u.Cli.publish_file_changes
            tests.tm.that(
                tests.tm.ok(publish([change(target, b"one")], lock_path=lock)),
                eq=(target,),
            )
            tests.tm.that(target.read_bytes(), eq=b"one")
            tests.tm.ok(publish([change(target, b"two")], lock_path=lock))
            tests.tm.that(target.read_bytes(), eq=b"two")
            tests.tm.that(
                tests.tm.ok(publish([change(target, b"two")], lock_path=lock)),
                eq=(),
            )
            tests.tm.ok(publish([change(target, None)], lock_path=lock))
            tests.tm.that(target.exists(), eq=False)
        finally:
            tests.FlextCliSettings.reset_for_testing()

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
        tests.tm.fail(tests.u.Cli.publish_file_changes(batch, lock_path=lock))
        tests.tm.that(first.exists(), eq=False)
        tests.tm.that(second.read_bytes(), eq=b"foreign")
