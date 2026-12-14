"""Portable publication, permission-mode, link, and failure contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import stat
import sys
import tempfile
from pathlib import Path

import flext_infra
import pytest

import tests


class TestsFlextCliAtomicFileContract:
    """Observable atomic-write behavior shared by text and binary APIs."""

    @staticmethod
    @pytest.mark.parametrize("content", [b"", bytes(range(256))])
    def test_binary_snapshot_json_roundtrip_preserves_exact_state(
        tmp_path: Path, content: bytes
    ) -> None:
        """Native binary snapshots survive JSON transport without UTF-8 coercion."""
        path = tmp_path / "snapshot.bin"
        path.write_bytes(content)
        state = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_state(path, required=True)
        )

        restored = tests.m.Cli.AtomicFileState.model_validate_json(
            state.model_dump_json()
        )

        tests.tm.that(restored, eq=state)
        tests.tm.that(restored.content, eq=content)
        tests.tm.ok(tests.u.Cli.atomic_verify_binary_file_states((restored,)))

    @staticmethod
    @pytest.mark.parametrize("change", ["content", "remove", "create"])
    def test_binary_snapshot_rejects_changed_physical_source(
        tmp_path: Path, change: str
    ) -> None:
        """Detect changed bytes, removed files and invalidated absence witnesses."""
        path = tmp_path / "snapshot.bin"
        if change != "create":
            path.write_bytes(b"before")
        state = tests.tm.ok(tests.u.Cli.atomic_read_binary_file_state(path))
        if change == "remove":
            path.unlink()
        else:
            path.write_bytes(b"change")

        tests.tm.fail(
            tests.u.Cli.atomic_verify_binary_file_states((state,)),
            has="atomic source changed",
        )

    @staticmethod
    def test_identical_replacement_preserves_only_read_only_observation(
        tmp_path: Path,
    ) -> None:
        """An identical replacement changes destination identity."""
        path = tmp_path / "snapshot.bin"
        path.write_bytes(b"same")
        state = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_state(path, required=True)
        )
        replacement = tmp_path / "replacement.bin"
        replacement.write_bytes(b"same")
        replacement.replace(path)

        tests.tm.ok(
            tests.u.Cli.atomic_verify_binary_file_states((), read_only_states=(state,))
        )
        tests.tm.fail(
            tests.u.Cli.atomic_verify_binary_file_states((state,)),
            has="atomic source changed",
        )

    @staticmethod
    @pytest.mark.parametrize("suffix", [".py", ".pyi"])
    @pytest.mark.parametrize("change", ["content", "remove", "create"])
    def test_source_snapshot_failure_reports_exact_nonsecret_bytes(
        tmp_path: Path, suffix: str, change: str
    ) -> None:
        """Describe only attested source receipts without changing their bytes."""
        path = tmp_path / f"source{suffix}"
        before = None if change == "create" else b"before\r\n"
        after = None if change == "remove" else b"change\n"
        if before is not None:
            path.write_bytes(before)
        state = tests.tm.ok(tests.u.Cli.atomic_read_binary_file_state(path))
        if after is None:
            path.unlink()
        else:
            path.write_bytes(after)

        result = tests.u.Cli.atomic_verify_binary_file_states(
            (state,), nonsecret_source_paths=(path,)
        )

        tests.tm.fail(result, has="atomic source changed")
        for label, content in (("expected", before), ("observed", after)):
            tests.tm.that(
                result.error or "",
                has=f"{label}_content_type={type(content).__name__}",
            )
            tests.tm.that(
                result.error or "",
                has=f"{label}_content_length="
                f"{len(content) if content is not None else None}",
            )
            digest = tests.u.Cli.sha256_bytes(content) if content is not None else None
            tests.tm.that(result.error or "", has=f"{label}_content_sha256={digest}")
        tests.tm.that(state.content, eq=before)
        tests.tm.that(path.read_bytes() if path.exists() else None, eq=after)
        tests.tm.fail("before" in (result.error or ""))
        tests.tm.fail("change\\n" in (result.error or ""))

    @staticmethod
    @pytest.mark.parametrize(
        ("name", "attested"),
        [("credentials.env", False), ("credentials.env", True), ("source.py", False)],
    )
    def test_snapshot_diagnostics_do_not_disclose_arbitrary_payloads(
        tmp_path: Path, name: str, *, attested: bool
    ) -> None:
        """Keep generic and non-source receipts private even with an allowlist."""
        path = tmp_path / name
        before = b"private-original"
        after = b"private-replacement"
        path.write_bytes(before)
        state = tests.tm.ok(tests.u.Cli.atomic_read_binary_file_state(path))
        path.write_bytes(after)

        result = tests.u.Cli.atomic_verify_binary_file_states(
            (state,), nonsecret_source_paths=(path,) if attested else ()
        )

        tests.tm.fail(result, has="atomic source changed")
        for content in (before, after):
            tests.tm.fail(content.decode() in (result.error or ""))
            tests.tm.fail(tests.u.Cli.sha256_bytes(content) in (result.error or ""))
        tests.tm.fail("content_sha256=" in (result.error or ""))
        tests.tm.that(path.read_bytes(), eq=after)

    @staticmethod
    def test_source_diagnostics_preserve_conflict_and_link_guards(
        tmp_path: Path,
    ) -> None:
        """An attested source never bypasses conflicting receipts or symlinks."""
        path = tmp_path / "source.py"
        path.write_bytes(b"original")
        original = tests.tm.ok(tests.u.Cli.atomic_read_binary_file_state(path))
        path.write_bytes(b"replacement")
        replacement = tests.tm.ok(tests.u.Cli.atomic_read_binary_file_state(path))
        tests.tm.fail(
            tests.u.Cli.atomic_verify_binary_file_states(
                (original, replacement), nonsecret_source_paths=(path,)
            ),
            has="conflicting snapshots",
        )
        path.unlink()
        target = tmp_path / "target.py"
        target.write_bytes(b"original")
        path.symlink_to(target)
        tests.tm.fail(
            tests.u.Cli.atomic_verify_binary_file_states(
                (original,), nonsecret_source_paths=(path,)
            ),
            has="not a regular file",
        )
        tests.tm.that(target.read_bytes(), eq=b"original")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_text_write_persists_content(tmp_path: Path) -> None:
        """Keep the unconditional text facade on the strict atomic owner."""
        path = tmp_path / "atomic.txt"

        tests.tm.ok(tests.u.Cli.atomic_write_text_file(path, "hello atomic"))

        tests.tm.that(path.read_text(encoding="utf-8"), eq="hello atomic")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_new_file_matches_host_secure_temporary_mode(tmp_path: Path) -> None:
        """Use the host's canonical secure temporary-file permission mode."""
        descriptor, reference_name = tempfile.mkstemp(dir=tmp_path)
        os.close(descriptor)
        reference = tmp_path / Path(reference_name).name
        expected_mode = stat.S_IMODE(reference.stat().st_mode)
        reference.unlink()
        path = tmp_path / "atomic.txt"

        tests.tm.ok(tests.u.Cli.atomic_write_text_file(path, "created"))

        tests.tm.that(stat.S_IMODE(path.stat().st_mode), eq=expected_mode)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    @pytest.mark.parametrize("requested_mode", [0o640, 0o750])
    def test_text_write_preserves_host_permission_mode(
        tmp_path: Path,
        requested_mode: int,
    ) -> None:
        """Retain the mode the host applied to a uniquely owned regular file."""
        path = tmp_path / "atomic.txt"
        path.write_text("before", encoding="utf-8")
        path.chmod(requested_mode)
        expected_mode = stat.S_IMODE(path.stat().st_mode)

        tests.tm.ok(tests.u.Cli.atomic_write_text_file(path, "after"))

        tests.tm.that(path.read_text(encoding="utf-8"), eq="after")
        tests.tm.that(stat.S_IMODE(path.stat().st_mode), eq=expected_mode)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_binary_write_preserves_host_permission_mode(tmp_path: Path) -> None:
        """Apply the same permission-mode contract through the binary API."""
        path = tmp_path / "atomic.bin"
        path.write_bytes(b"before")
        path.chmod(0o640)
        expected_mode = stat.S_IMODE(path.stat().st_mode)

        tests.tm.ok(tests.u.Cli.files_write_binary(path, b"after"))

        tests.tm.that(path.read_bytes(), eq=b"after")
        tests.tm.that(stat.S_IMODE(path.stat().st_mode), eq=expected_mode)

    @pytest.mark.parametrize("link_kind", ["symbolic"])
    def test_unconditional_write_rejects_linked_destination(
        self,
        tmp_path: Path,
        link_kind: str,
    ) -> None:
        """Reject non-regular linked names through the atomic-write facade."""
        owner, destination = self._linked_destination(tmp_path, link_kind)
        owner_inode = owner.lstat().st_ino
        destination_inode = destination.lstat().st_ino

        result = tests.u.Cli.atomic_write_text_file(destination, "replacement")

        tests.tm.fail(result)
        tests.tm.that(owner.read_text(encoding="utf-8"), eq="owner")
        tests.tm.that(destination.read_text(encoding="utf-8"), eq="owner")
        tests.tm.that(owner.lstat().st_ino, eq=owner_inode)
        tests.tm.that(destination.lstat().st_ino, eq=destination_inode)

    @pytest.mark.parametrize(
        ("link_kind", "error_fragment"),
        [("symbolic", "not a regular file")],
    )
    def test_snapshot_rejects_linked_destination(
        self,
        tmp_path: Path,
        link_kind: str,
        error_fragment: str,
    ) -> None:
        """Reject non-regular pathnames; hard destinations read fine."""
        owner, destination = self._linked_destination(tmp_path, link_kind)

        result = tests.u.Cli.atomic_read_binary_file_state(destination, required=True)

        tests.tm.fail(result)
        tests.tm.that(result.error or "", has=error_fragment)
        tests.tm.that(owner.read_text(encoding="utf-8"), eq="owner")

    def test_snapshot_reads_hardlinked_destination(self, tmp_path: Path) -> None:
        """A hard destination is safe to read under the d75f50d5 law.

        The state captures the observed link count instead of refusing, so
        package-manager-hardlinked content (uv link-mode) splices cleanly.
        """
        owner, destination = self._linked_destination(tmp_path, "hard")

        result = tests.u.Cli.atomic_read_binary_file_state(destination, required=True)

        tests.tm.ok(result)
        tests.tm.that(result.value.content, eq=b"owner")
        tests.tm.that(result.value.link_count, eq=2)
        tests.tm.that(owner.read_text(encoding="utf-8"), eq="owner")

    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_unconditional_write_replaces_hardlinked_destination(
        self,
        tmp_path: Path,
    ) -> None:
        """Writing over a hard destination replaces that pathname only.

        The owner keeps its inode and bytes; the destination gets fresh
        content on a new inode, ending the hardlink share.
        """
        owner, destination = self._linked_destination(tmp_path, "hard")
        owner_inode = owner.lstat().st_ino

        result = tests.u.Cli.atomic_write_text_file(destination, "replacement")

        tests.tm.ok(result)
        tests.tm.that(owner.read_text(encoding="utf-8"), eq="owner")
        tests.tm.that(destination.read_text(encoding="utf-8"), eq="replacement")
        tests.tm.that(owner.lstat().st_ino, eq=owner_inode)
        tests.tm.that(destination.lstat().st_ino != owner_inode)

    @pytest.mark.slow
    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_write_failure_after_staging_leaves_no_partial_file(
        tmp_path: Path,
    ) -> None:
        """Expose a real host write failure without publishing partial state."""
        path = tmp_path / "atomic.txt"
        if os.name == "nt":
            path.write_text("before", encoding="utf-8")
            before = tests.u.Cli.atomic_read_binary_file_state(path, required=True)
            tests.tm.ok(before)
            with path.open("rb"):
                result = tests.u.Cli.atomic_write_text_file_guarded(
                    before.value,
                    "replacement",
                )
            tests.tm.fail(result)
            tests.tm.that(path.read_text(encoding="utf-8"), eq="before")
            return
        script = """
import resource
import signal
import sys
from pathlib import Path
from flext_cli import u

resource.setrlimit(resource.RLIMIT_FSIZE, (1, 1))
signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
before = u.Cli.atomic_read_binary_file_state(Path(sys.argv[1]))
if before.failure:
    raise SystemExit(3)
result = u.Cli.atomic_write_text_file_guarded(before.value, "replacement")
raise SystemExit(0 if result.failure else 2)
"""
        completed = tests.u.Cli.run(
            (sys.executable, "-c", script, str(path)),
            tests.m.Cli.RunRequest(timeout=30, check=False),
        )
        tests.tm.ok(completed)
        tests.tm.that(
            tests.u.Cli.process_succeeded(completed.value.outcome),
            eq=True,
            msg=completed.value.stderr,
        )
        tests.tm.fail(path.exists())
        tests.tm.that(tuple(tmp_path.iterdir()), eq=())

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_timer_interrupt_preserves_cause_and_removes_authenticated_stage(
        tmp_path: Path,
    ) -> None:
        """Preserve timer failure and never delete unauthenticated staging."""
        script = """
import signal
import sys
from pathlib import Path
from flext_cli import u

class AtomicDeadline(BaseException):
    pass

root = Path(sys.argv[1])
destination = root / "published.txt"
interrupted = {}
deadline = AtomicDeadline("atomic deadline")

def expire(_signum, _frame):
    # Disarm before any check: the glob below is slow enough (tens of
    # microseconds against a 0.1ms period) that a still-armed repeating
    # timer can re-enter this handler before it returns, recursing without
    # bound. Re-arming only on the negative branch keeps the polling alive
    # without ever letting two invocations overlap.
    signal.setitimer(signal.ITIMER_REAL, 0)
    stages = tuple(root.glob(".flext-atomic-*.tmp"))
    if stages:
        for path in stages:
            state = path.lstat()
            interrupted[path] = (state.st_dev, state.st_ino, state.st_size)
        raise deadline
    signal.setitimer(signal.ITIMER_REAL, 0.0001, 0.0001)

signal.signal(signal.SIGALRM, expire)
signal.setitimer(signal.ITIMER_REAL, 0.0001, 0.0001)
try:
    u.Cli.atomic_write_text_file(destination, "x" * (64 * 1024 * 1024))
except AtomicDeadline as error:
    signal.setitimer(signal.ITIMER_REAL, 0)
    if error is not deadline or error.__cause__ is not None:
        raise SystemExit(3)
    if destination.exists():
        raise SystemExit(4)
    for path in root.iterdir():
        state = path.lstat()
        if interrupted.get(path) != (state.st_dev, state.st_ino, state.st_size):
            raise SystemExit(5)
    print(len(tuple(root.iterdir())))
    raise SystemExit(0)
raise SystemExit(2)
"""

        completed = tests.u.Cli.run(
            (sys.executable, "-c", script, str(tmp_path)),
            tests.m.Cli.RunRequest(check=False),
        )

        tests.tm.ok(completed)
        tests.tm.that(
            tests.u.Cli.process_succeeded(completed.value.outcome),
            eq=True,
            msg=completed.value.stderr,
        )
        tests.tm.that(
            len(tuple(tmp_path.iterdir())), eq=int(completed.value.stdout.strip())
        )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    @pytest.mark.parametrize("phase", ["before-registration", "authenticated"])
    def test_interrupt_cleanup_requires_captured_inode_identity(
        tmp_path: Path,
        phase: str,
    ) -> None:
        """Keep an unowned entry and remove an owned inode on the same failure."""
        script = """
import os
import sys
from pathlib import Path
from flext_cli import u

class Interrupted(BaseException):
    pass

root = Path(sys.argv[1])
phase = sys.argv[2]
destination = root / 'published.txt'
failure = Interrupted('interrupted')
observed = {}
fired = False

def interrupt(event, args):
    global fired
    if fired:
        return
    if phase == 'before-registration' and event == 'open':
        name = args[0]
        if not isinstance(name, str) or not name.startswith('.flext-atomic-'):
            return
        fired = True
        path = root / name
        path.write_bytes(b'independent owner')
        state = path.lstat()
        observed[path] = (state.st_dev, state.st_ino, path.read_bytes())
        raise failure
    if phase == 'authenticated' and event == 'os.chmod':
        if not isinstance(args[0], int):
            return
        fired = True
        state = os.fstat(args[0])
        for path in root.glob('.flext-atomic-*.tmp'):
            current = path.lstat()
            if (current.st_dev, current.st_ino) == (state.st_dev, state.st_ino):
                observed[path] = (current.st_dev, current.st_ino, path.read_bytes())
        raise failure

before = u.Cli.atomic_read_binary_file_state(destination).unwrap()
sys.addaudithook(interrupt)
try:
    u.Cli.atomic_write_binary_file_guarded(before, b'written', permission_mode=0o600)
except Interrupted as error:
    if error is not failure or error.__cause__ is not None or not fired:
        raise SystemExit(2)
    if destination.exists() or len(observed) != 1:
        raise SystemExit(3)
    if phase == 'authenticated':
        if tuple(root.iterdir()):
            raise SystemExit(4)
    else:
        for path, before in observed.items():
            after = path.lstat()
            if (after.st_dev, after.st_ino, path.read_bytes()) != before:
                raise SystemExit(5)
    raise SystemExit(0)
raise SystemExit(6)
"""
        completed = tests.tm.ok(
            tests.u.Cli.run(
                (sys.executable, "-c", script, str(tmp_path), phase),
                tests.m.Cli.RunRequest(check=False),
            ),
        )
        tests.tm.that(
            tests.u.Cli.process_succeeded(completed.outcome),
            eq=True,
            msg=completed.stderr,
        )

    @staticmethod
    def test_unwritable_parent_fails(tmp_path: Path) -> None:
        """Expose an invalid destination through the public result contract.

        The parent path crosses a regular file, so no directory can be created
        there for any user, root included, and nothing is written outside
        ``tmp_path``.
        """
        blocker = tmp_path / "blocker"
        blocker.write_text("not a directory", encoding="utf-8")

        result = tests.u.Cli.atomic_write_text_file(blocker / "x" / "file.txt", "x")

        tests.tm.fail(result)
        tests.tm.that(blocker.read_text(encoding="utf-8"), eq="not a directory")

    @staticmethod
    def _linked_destination(tmp_path: Path, link_kind: str) -> tuple[Path, Path]:
        """Create one real linked pathname for public behavior tests.

        Returns:
            The resulting ``tuple[Path, Path]``.

        """
        owner = tmp_path / "owner.txt"
        owner.write_text("owner", encoding="utf-8")
        destination = tmp_path / "atomic.txt"
        if link_kind == "symbolic":
            destination.symlink_to(owner)
        else:
            os.link(owner, destination)
        return owner, destination
