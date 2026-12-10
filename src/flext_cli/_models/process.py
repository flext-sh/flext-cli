"""Canonical launch options for the public CLI process runtime.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import contextlib
import threading
from collections.abc import Callable, Mapping, MutableSequence, Sequence
from pathlib import Path
from typing import ClassVar, Literal, Self

from flext_core import m

from flext_cli import p, t
from flext_cli._models._base import (
    FlextCliModelsBasePart01,
    FlextCliModelsBasePart02,
    FlextCliModelsBasePart09,
)


class FlextCliModelsProcess:
    """Process input declarations exposed through ``m.Cli``."""

    class PythonScriptExecution(m.FrozenModel):
        """Source execution metadata consumed by a script invocation producer."""

        module: str = m.Field(
            pattern=r"^[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*$",
            description="Native declaring module of the script entrypoint",
        )
        role: Literal["isolated-stdlib"] = m.Field(
            description="Entrypoint cannot import framework or site dependencies",
        )

        @m.computed_field
        @property
        def python_flags(self) -> tuple[Literal["-I"], Literal["-S"]]:
            """Derive the interpreter protocol from the isolated stdlib role."""
            return ("-I", "-S")

    class ProcessNativePolicyProbe(m.Value):
        """One original native denial observation in the bootstrap receipt."""

        syscall: str = m.Field(
            min_length=1, description="Declared symbolic syscall actually attempted"
        )
        observed_errno: int = m.Field(
            ge=0, description="Original errno returned by the denied native syscall"
        )

    class ProcessNativeToolEvidence(m.ContractModel):
        """Native tool row serialized by the existing bootstrap receipt owner."""

        role: Literal["isolation-launcher", "policy-compiler"] = m.Field(
            description="Declared native capability qualified by this bootstrap row"
        )
        artifact_receipt: FlextCliModelsBasePart02.AtomicFileReceipt = m.Field(
            description="Immutable receipt for the qualified native executable",
        )
        declaration_inputs: tuple[
            FlextCliModelsBasePart02.AtomicFileReceipt,
            ...,
        ] = m.Field(min_length=1, description="Captured qualification declarations")
        installation_inputs: tuple[
            FlextCliModelsBasePart02.AtomicFileReceipt,
            ...,
        ] = m.Field(min_length=1, description="Captured native installation inputs")
        source_inputs: tuple[
            FlextCliModelsBasePart02.AtomicFileReceipt,
            ...,
        ] = m.Field(
            min_length=1,
            description="Captured source inputs for native qualification",
        )
        native_build_outcome: FlextCliModelsBasePart01.ProcessOutcome = m.Field(
            description="Causal outcome of the native compiler build",
        )
        native_abi_probe_outcome: FlextCliModelsBasePart01.ProcessOutcome = m.Field(
            description="Causal outcome of the native ABI qualification probe",
        )
        native_policy_probe_outcome: FlextCliModelsBasePart01.ProcessOutcome = m.Field(
            description="Original native socket and io_uring denial probe outcome",
        )
        policy_sha256: str = m.Field(
            pattern=r"^[0-9a-f]{64}$",
            description="Exact process-owner policy request proven by native probes",
        )
        native_policy_probes: tuple[
            FlextCliModelsProcess.ProcessNativePolicyProbe, ...
        ] = m.Field(
            description="Original attempted syscall observations, never inferred"
        )
        probe_compiler_receipt: FlextCliModelsBasePart02.AtomicFileReceipt = m.Field(
            description="Exact compiler whose filter supplied the native denial probes"
        )
        abi_reference: FlextCliModelsBasePart02.AtomicFileReceipt = m.Field(
            description="Captured independently elected native ABI reference",
        )
        architecture: str = m.Field(
            min_length=1,
            description="Qualified native executable architecture",
        )

    class ProcessNativeToolQualification(ProcessNativeToolEvidence):
        """Caller-bound projection over one current native bootstrap report row."""

        issuer_receipt: FlextCliModelsBasePart02.AtomicFileState = m.Field(
            description="Exact existing bootstrap report containing this evidence row"
        )
        artifact: FlextCliModelsBasePart02.AtomicFileState = m.Field(
            description="Captured exact compiler bytes matching the installed receipt"
        )

    class ProcessNativeQualificationReceipt[ContextT, IssueT, OutcomeT](
        m.ContractModel
    ):
        """Original operation receipt shared with its issuing domain."""

        runtime_context: ContextT | None = m.Field(
            default=None,
            description="Authenticated installed association retained across failure",
        )
        root: Path = m.Field(description="Repository actually attempted")
        executed: bool = m.Field(description="Original operation was invoked")
        outcome: OutcomeT | None = m.Field(
            description="Native outcome independent of report transport"
        )
        native_exit_code: int | None = m.Field(
            default=None, description="Original native shell exit status"
        )
        stage: t.NonEmptyStr | None = m.Field(
            default=None, description="Original bootstrap stage reached"
        )
        completed: bool | None = m.Field(
            default=None, description="Original bootstrap reached its final stage"
        )
        applicability: str = m.Field(
            default="", description="Declaration policy preventing execution"
        )
        files: tuple[Path, ...] = m.Field(
            default=(), description="Paths returned by the original operation owner"
        )
        issues: tuple[IssueT, ...] = m.Field(
            default=(), description="Native findings retained from the issuing domain"
        )

        native_tool_qualifications: tuple[
            FlextCliModelsProcess.ProcessNativeToolEvidence, ...
        ] = m.Field(
            default=(), description="Native tool evidence in the original receipt"
        )

    class ProcessNativeQualificationReport[ContextT, IssueT, OutcomeT](m.ContractModel):
        """Declared scope and original receipts shared with the issuing domain."""

        root: Path = m.Field(description="Invoking repository root")
        operation: t.NonEmptyStr = m.Field(description="Public operation name")
        scope: tuple[Path, ...] = m.Field(
            description="Roots discovered once before the original batch"
        )
        candidate_sha: str | None = m.Field(
            default=None, description="Original Git candidate when available"
        )
        candidate_read_exit_code: int | None = m.Field(
            default=None, description="Original Git metadata read status"
        )

        receipts: tuple[
            FlextCliModelsProcess.ProcessNativeQualificationReceipt[
                ContextT, IssueT, OutcomeT
            ],
            ...,
        ] = m.Field(description="Original workspace operation receipts")

    class ProcessReadOnlyIsolation(m.ContractModel):
        """Qualified Linux confinement inputs consumed by the process owner."""

        platform: Literal["linux"] = m.Field(description="Declared native capability")
        architecture: str = m.Field(min_length=1, description="Qualified filter ABI")
        launcher: FlextCliModelsProcess.ProcessNativeToolQualification = m.Field(
            description="Bootstrap-qualified static native Bubblewrap launcher"
        )
        launcher_declaration: FlextCliModelsBasePart02.AtomicFileState = m.Field(
            description="Independently elected canonical launcher declaration"
        )
        policy_compiler: FlextCliModelsProcess.ProcessNativeToolQualification = m.Field(
            description="Bootstrap-qualified static native libseccomp policy compiler"
        )
        compiler_declaration: FlextCliModelsBasePart02.AtomicFileState = m.Field(
            description="Independently elected canonical compiler declaration"
        )
        sources: tuple[
            FlextCliModelsBasePart02.AtomicFileState,
            ...,
        ] = m.Field(
            min_length=1, description="Captured source, metadata and resource bytes"
        )
        runtime_trees: tuple[
            FlextCliModelsBasePart09.AtomicPhysicalTreeManifest, ...
        ] = m.Field(description="Authenticated read-only interpreter and system roots")
        runtime_files: tuple[
            FlextCliModelsBasePart02.AtomicFileState,
            ...,
        ] = m.Field(
            description="Authenticated read-only runtime files outside those roots"
        )
        environment: tuple[tuple[str, str], ...] = m.Field(
            description="Complete child environment, without inherited host variables"
        )

    class ProcessFixtureCheckout(m.FrozenModel):
        """Caller-elected persistent checkout and its independent source origin."""

        backing: FlextCliModelsBasePart09.AtomicPhysicalTreeManifest = m.Field(
            description="Authenticated private physical working directory"
        )
        source_root: Path = m.Field(description="Original root of captured sources")
        persistent_filenames: tuple[str, ...] = m.Field(
            min_length=1, description="Exact durable regular files allowed at the root"
        )
        persistent_directory_suffix: str | None = m.Field(
            default=None,
            min_length=1,
            description="Allowed filename suffix in the durable child directory",
        )

    class ProcessFixtureIsolation(ProcessReadOnlyIsolation):
        """Qualified process isolation with explicit writable fixture directories."""

        runtime_tree_roots: tuple[Path, ...] = m.Field(
            default=(),
            description="Runtime roots authenticated by the launcher for this fixture",
        )
        output_directory: FlextCliModelsBasePart09.AtomicPhysicalTreeManifest = m.Field(
            description="Initially empty caller-owned fixture output tree"
        )
        persistent_directory: (
            FlextCliModelsBasePart09.AtomicPhysicalTreeManifest | None
        ) = m.Field(default=None, description="Dedicated persistent fixture data")
        private_checkout: FlextCliModelsProcess.ProcessFixtureCheckout | None = m.Field(
            default=None, description="Explicit persistent checkout backing for cwd"
        )

    class ProcessOptions(m.ArbitraryTypesModel):
        """Child input, environment, and durable-output execution options."""

        env: Mapping[str, str] | None = m.Field(
            default=None,
            description="Environment overrides for the child process.",
        )
        remove_env_keys: Sequence[str] = m.Field(
            default=(),
            description="Environment keys to remove before child execution.",
        )
        inherit_environment: bool = m.Field(
            default=True, description="Overlay the caller environment or replace it"
        )
        input_data: str | bytes | None = m.Field(
            default=None,
            description="Text or byte payload supplied to child stdin.",
        )
        inherit_stdin: bool = m.Field(
            default=False,
            description=(
                "Hand the caller's stdin (terminal or pipe) to the child instead"
                " of the null device; the child stays inside the owned process"
                " group and receives forwarded operator signals."
            ),
        )
        live: bool = m.Field(
            default=False,
            description="Mirror child output to live sinks.",
        )
        heartbeat_seconds: float | None = m.Field(
            default=None,
            description="Interval between live progress heartbeats.",
        )
        deadline: t.Port[p.Cli.ProcessDeadline] | None = m.Field(
            default=None,
            description="Absolute deadline and termination grace policy.",
        )
        pass_fds: t.InstanceOfSequence[int] = m.Field(
            default=(),
            description="File descriptors inherited by the child process.",
        )
        stderr_file: t.Cli.TextPath | None = m.Field(
            default=None,
            description="Separate durable stderr destination for durable output.",
        )
        isolation: (
            FlextCliModelsProcess.ProcessFixtureIsolation
            | FlextCliModelsProcess.ProcessReadOnlyIsolation
            | None
        ) = m.Field(
            default=None, description="Explicit native read-only confinement request"
        )
        signal_wave: t.Port[p.Cli.SignalWave] | None = m.Field(
            default=None,
            description="Signal wave a worker-thread lifecycle subscribes to.",
        )

        @m.model_validator(mode="after")
        def _validate_stdin_source(self) -> Self:
            if self.inherit_stdin and self.input_data is not None:
                msg = "child stdin has one source: inherit_stdin or input_data"
                raise ValueError(msg)
            return self

    class RuntimeProcessRequest(m.ArbitraryTypesModel):
        """Resolved launch inputs shared by preparation and process creation."""

        # Borrow the sequence: iteration belongs after signal handlers are installed.
        cmd: t.InstanceOfSequence[str] = m.Field(
            description="Executable and ordered child arguments.",
        )
        output_path: Path | None = m.Field(
            default=None,
            description="Durable stdout destination, combined when stderr has no sink.",
        )
        stderr_path: Path | None = m.Field(
            default=None,
            description="Separate durable stderr destination.",
        )
        cwd: t.Cli.TextPath | None = m.Field(
            default=None,
            description="Working directory for child execution.",
        )
        env: Mapping[str, str] | None = m.Field(
            default=None,
            description="Resolved environment for child execution.",
        )
        input_data: str | bytes | None = m.Field(
            default=None,
            description="Text or byte payload supplied to child stdin.",
        )
        inherit_stdin: bool = m.Field(
            default=False,
            description="Child reads the caller's stdin instead of the null device.",
        )
        capture_output: bool = m.Field(
            default=True,
            description="Retain child stdout and stderr in memory.",
        )
        live: bool = m.Field(
            default=False,
            description="Mirror child output to live sinks.",
        )
        heartbeat_seconds: float | None = m.Field(
            default=None,
            description="Interval between live progress heartbeats.",
        )
        timeout: int | None = m.Field(
            default=None,
            description="Relative child execution timeout in seconds.",
        )
        deadline: t.Port[p.Cli.ProcessDeadline] | None = m.Field(
            default=None,
            description="Absolute deadline and termination grace policy.",
        )
        isolation: (
            FlextCliModelsProcess.ProcessFixtureIsolation
            | FlextCliModelsProcess.ProcessReadOnlyIsolation
            | None
        ) = m.Field(default=None, description="Immutable native confinement inputs")
        pass_fds: tuple[int, ...] = m.Field(
            default=(),
            description="Explicit descriptors inherited by an ordinary child",
        )
        signal_wave: t.Port[p.Cli.SignalWave] | None = m.Field(
            default=None,
            description="Signal wave a worker-thread lifecycle subscribes to.",
        )

    class RuntimeProcessState(m.ArbitraryTypesModel):
        """Mutable ownership and causal evidence for exactly one lifecycle."""

        model_config: ClassVar[t.ConfigDict] = m.ConfigDict(
            arbitrary_types_allowed=True,
            validate_assignment=False,
        )
        process: t.Port[p.Cli.ProcessHandle] | None = m.Field(
            default=None,
            description="Owned root child process handle.",
        )
        waiter: t.Port[threading.Thread] | None = m.Field(
            default=None,
            description="Thread responsible for reaping the root child.",
        )
        durable_log: t.Port[p.Cli.RuntimeBinaryStream] | None = m.Field(
            default=None,
            description="Owned stream for durable stdout or combined child output.",
        )
        durable_stderr: t.Port[p.Cli.RuntimeBinaryStream] | None = m.Field(
            default=None,
            description="Owned stream for separate durable child stderr.",
        )
        job_handle: int = m.Field(
            default=0,
            description="Windows job handle owning the child boundary.",
        )
        failures: MutableSequence[str] = m.Field(
            default_factory=list,
            description="Causal failures collected during execution.",
        )
        cleanup_errors: MutableSequence[str] = m.Field(
            default_factory=list,
            description="Failures collected while releasing resources.",
        )
        restore_handlers: MutableSequence[Callable[[], None]] = m.Field(
            default_factory=list[Callable[[], None]],
            description="Callbacks restoring the parent signal handlers.",
        )
        forwarded_signals: MutableSequence[int] = m.Field(
            default_factory=list[int],
            description="Signal numbers registered for forwarding.",
        )
        received_signals: MutableSequence[int] = m.Field(
            default_factory=list[int],
            description="Parent signals received during this lifecycle.",
        )
        return_codes: MutableSequence[int] = m.Field(
            default_factory=list[int],
            description="Root child return codes recorded by the waiter.",
        )
        stdout_output: t.Port[bytearray] = m.Field(
            default_factory=bytearray,
            description="Mutable byte-exact captured stdout buffer.",
        )
        stderr_output: t.Port[bytearray] = m.Field(
            default_factory=bytearray,
            description="Mutable byte-exact captured stderr buffer.",
        )
        pump_streams: MutableSequence[
            tuple[t.Port[threading.Thread], t.Port[p.Cli.RuntimeClosableStream]]
        ] = m.Field(
            default_factory=list[
                tuple[t.Port[threading.Thread], t.Port[p.Cli.RuntimeClosableStream]]
            ],
            description="Owned output pump threads paired with their source streams.",
        )
        input_pump: (
            tuple[t.Port[threading.Thread], t.Port[p.Cli.RuntimeClosableStream]] | None
        ) = m.Field(
            default=None,
            description="Owned stdin pump thread paired with its sink stream.",
        )
        pump_stop: t.Port[threading.Event] = m.Field(
            default_factory=threading.Event,
            description="Request for output pumps to stop.",
        )
        process_done: t.Port[threading.Event] = m.Field(
            default_factory=threading.Event,
            description="Notification that the root was reaped.",
        )
        wake: t.Port[threading.Event] = m.Field(
            default_factory=threading.Event,
            description="Notification of new lifecycle evidence.",
        )
        stack: t.Port[contextlib.ExitStack] = m.Field(
            default_factory=contextlib.ExitStack,
            description="Owner of lifecycle resource cleanup.",
        )
        return_code: int | None = m.Field(
            default=None,
            description="Final observed root child return code.",
        )
        timed_out: bool = m.Field(
            default=False,
            description="Whether child execution exhausted its deadline.",
        )
        final_deadline: float | None = m.Field(
            default=None,
            description="Monotonic deadline bounding final lifecycle cleanup.",
        )
        cleanup_complete: bool = m.Field(
            default=False,
            description="Whether child reaping and output draining completed.",
        )
        primary_error: t.Port[Exception] | None = m.Field(
            default=None,
            description="Primary exception retaining causal cleanup notes.",
        )

    class RuntimeOutputTarget(m.ArbitraryTypesModel):
        """Destinations for one byte-exact output pump."""

        durable_log: t.Port[p.Cli.RuntimeBinaryStream] | None = m.Field(
            default=None,
            description="Durable sink receiving byte-exact child output.",
        )
        captured_output: t.Port[bytearray] | None = m.Field(
            default=None,
            description="Mutable buffer retaining captured child output.",
        )
        live_fd: int | None = m.Field(
            default=None,
            description="Descriptor receiving mirrored live child output.",
        )

    class RuntimeSpawnOptions(m.ArbitraryTypesModel):
        """Pipe, stdin, session, and platform creation policy for one child."""

        capture_output: bool = m.Field(
            description="Create pipes for capturing child output.",
        )
        combine_output: bool = m.Field(
            description="Combine child stderr into its stdout pipe.",
        )
        creation_flags: int = m.Field(
            default=0,
            description="Platform flags used when creating the child process.",
        )
        pass_fds: tuple[int, ...] = m.Field(
            default=(), description="Process-owner descriptors consumed by confinement"
        )
        start_new_session: bool | None = m.Field(
            default=None,
            description=(
                "Explicit child session ownership; absent applies the engine's"
                " platform containment default (a new session on POSIX)."
            ),
        )
        stdin_mode: Literal["devnull", "inherit", "pipe"] = m.Field(
            default="devnull",
            description=(
                "Child stdin policy when no explicit handle is supplied:"
                " a captured pipe, the inherited parent stdin, or the null device."
            ),
        )

    class ProcessCapRequest(m.StrictModel):
        """The resource ceiling a caller asks this process tree to run under.

        The caller declares the ceiling it wants; the platform decides which
        mechanism can deliver it. Every field is the ceiling itself, never a
        mechanism: no field names a cgroup file, a job object or a rlimit.
        """

        cpu_percent: int = m.Field(
            gt=0,
            description=(
                "CPU ceiling as a percentage of one core: 200 grants two cores."
            ),
        )
        memory_bytes: int = m.Field(
            gt=0,
            description="Resident memory ceiling of the whole process tree.",
        )
        nice: int = m.Field(
            ge=-20,
            le=19,
            description=(
                "Scheduling floor applied where the platform has one; only"
                " ever raised, so a caller cannot gain priority through it."
            ),
        )
        max_parallel: int = m.Field(
            gt=0,
            description="Jobs and worker threads granted to every spawned tool.",
        )
        deny_swap: bool = m.Field(
            default=True,
            description=(
                "Refuse swap to the tree where the platform accounts for it,"
                " so the memory ceiling cannot be paged around."
            ),
        )
        lowest_share: bool = m.Field(
            default=True,
            description=(
                "Take the lowest CPU and IO share the platform offers, so the"
                " tree yields to interactive work instead of competing."
            ),
        )

    class ProcessCapReport(m.StrictModel):
        """What a platform actually applied, named so a caller can prove it.

        ``enforced`` is the honest answer to "is the ceiling in effect?". A
        platform without the capability reports ``False`` with the reason and
        the portable limits it did apply; a platform that has the capability
        but failed to apply it is a failure, not a report.
        """

        mechanism: Literal["cgroup2", "job_object", "portable"] = m.Field(
            description="The platform mechanism that carried the ceiling.",
        )
        enforced: bool = m.Field(
            description="Whether the kernel now bounds this tree's CPU and memory.",
        )
        detail: str = m.Field(
            description="Why this mechanism was chosen, in one readable line.",
        )
        environment: t.StrMapping = m.Field(
            description="Parallelism variables exported into this process.",
        )


__all__: list[str] = ["FlextCliModelsProcess"]
