"""Executable resolution and deadline containment for ``u.Cli`` commands.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import time
import uuid
from pathlib import Path

import tests

_TOOL = "flext-probe-tool"


class TestsFlextCliRuntimeExecutableAndDeadline:
    """Bare names resolve per PATH; expired commands leave no process."""

    @staticmethod
    def _tool(directory: Path, label: str) -> Path:
        directory.mkdir(exist_ok=True)
        tool = directory / _TOOL
        tool.write_text(f"#!/bin/sh\nprintf {label}\n", encoding="utf-8")
        tool.chmod(0o755)
        return tool

    @staticmethod
    def _live_matching(argv: bytes) -> list[str]:
        live: list[str] = []
        for proc in Path("/proc").iterdir():
            if not proc.name.isdigit():
                continue
            try:
                cmdline = (proc / "cmdline").read_bytes()
                state = (proc / "stat").read_text(encoding="utf-8").split()[2]
            except OSError:
                continue
            if cmdline == argv and state != "Z":
                live.append(proc.name)
        return live

    @staticmethod
    def _stdout(command: list[str], **env: str) -> str:
        request = tests.m.Cli.RunRequest(env=env) if env else None
        return tests.tm.ok(tests.u.Cli.run(command, request)).stdout

    def test_path_change_resolves_again(self, tmp_path: Path) -> None:
        """A different effective PATH selects its own executable."""
        for label in ("first", "second"):
            self._tool(tmp_path / label, label)
            tests.tm.that(
                self._stdout([_TOOL], PATH=str(tmp_path / label)),
                eq=label,
            )

    def test_stale_cached_executable_is_resolved_again(self, tmp_path: Path) -> None:
        """A deleted cached binary is evicted and found in another entry."""
        first, second = tmp_path / "first", tmp_path / "second"
        second.mkdir()
        search_path = f"{first}:{second}"
        self._tool(first, "first")
        tests.tm.that(self._stdout([_TOOL], PATH=search_path), eq="first")
        (first / _TOOL).unlink()
        self._tool(second, "second")
        tests.tm.that(self._stdout([_TOOL], PATH=search_path), eq="second")

    def test_relative_path_entry_resolves_in_child_cwd(self, tmp_path: Path) -> None:
        """A relative PATH entry is left to the child's working directory."""
        self._tool(tmp_path / "bin", "relative")
        output = tests.tm.ok(
            tests.u.Cli.run(
                [_TOOL], tests.m.Cli.RunRequest(env={"PATH": "bin"}, cwd=tmp_path)
            ),
        )
        tests.tm.that(output.stdout, eq="relative")

    def test_separator_name_is_launched_verbatim(self, tmp_path: Path) -> None:
        """A name with a path separator is the caller's explicit path."""
        self._tool(tmp_path / "bin", "explicit")
        output = tests.tm.ok(
            tests.u.Cli.run([f"./bin/{_TOOL}"], tests.m.Cli.RunRequest(cwd=tmp_path))
        )
        tests.tm.that(output.stdout, eq="explicit")

    @staticmethod
    def test_environment_without_path_uses_default_search() -> None:
        """An explicit environment without PATH searches the default path."""
        output = tests.tm.ok(
            tests.u.Cli.run(
                ["sh", "-c", "printf ok"],
                tests.m.Cli.RunRequest(env={}, inherit_environment=False),
            ),
        )
        tests.tm.that(output.stdout, eq="ok")

    @staticmethod
    def test_missing_executable_fails_naming_it() -> None:
        """An absent program fails loudly with its name and code."""
        name = f"flext-absent-{uuid.uuid4().hex}"
        result = tests.u.Cli.run([name], tests.m.Cli.RunRequest(check=False))
        tests.tm.fail(result)
        tests.tm.that(result.error or "", has=name)
        tests.tm.that(result.error_code, eq=tests.c.Cli.ERROR_CODE_EXECUTABLE_NOT_FOUND)

    def test_deadline_kills_the_whole_process_group(self) -> None:
        """Expiry stops child and grandchild and reports a failure."""
        seconds = f"29.{uuid.uuid4().int % 10**6:06d}"
        argv = f"sleep\0{seconds}\0".encode()
        result = tests.u.Cli.run(
            ["sh", "-c", (f"sleep {seconds} & sleep {seconds}; wait")],
            tests.m.Cli.RunRequest(timeout=1),
        )
        tests.tm.fail(result)
        tests.tm.that(result.error or "", has="timed_out=True")
        tests.tm.that(result.error or "", has="elapsed=")
        give_up = time.monotonic() + 2
        while self._live_matching(argv) and time.monotonic() < give_up:
            time.sleep(0.05)
        tests.tm.that(self._live_matching(argv), empty=True)


__all__: list[str] = ["TestsFlextCliRuntimeExecutableAndDeadline"]
