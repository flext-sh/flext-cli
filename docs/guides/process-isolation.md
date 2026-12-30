# Read-only native process isolation

<!-- TOC START -->

- [Fixture outputs](#fixture-outputs)

<!-- TOC END -->

A console entry point can import `FlextCliProcess` from `flext_cli` and call its
`process_main` operation to establish the signal handlers and interpreter GC
settings before executing its command. This entry point shares the launch
implementation with `u.Cli.process_main`. Grouped command consumers can call
`FlextCli.reorder_prefixed_options` to normalize shared flags before dispatch.

`u.Cli.run` accepts an optional `isolation` field in its `m.Cli.RunRequest` (the field
inherited from `m.Cli.ProcessOptions`), for every `output` mode. The existing process
owner prepares and starts the isolated child; its deadline, byte streams, signals,
cleanup and `ProcessOutcome` retain the ordinary runtime contract.

Live lifecycle objects in `RuntimeProcessState` use `t.Port` declarations so the
model validates their native identities without copying thread, event, stream,
buffer, cleanup-stack or exception ownership. `ObservedFile.state` likewise keeps
the original native filesystem observation through its declared port; it does not
need a model-wide arbitrary-type exception.

While native capture owns interruption, each signal forwarder first records the
actual signal and wakes cleanup, then calls `p.Cli.ParentSignalObserver.on_operator_signal`
only when that signal's previous handler implements the method-only observer port.
It never invokes the previous handler's terminating action before owned children
are reaped. Non-observing, default and ignored handlers retain the same forwarding
and restoration behavior, and interruption reasons and negative-signal metadata
are unchanged. A profiler observer captures at most once per registration and
defers publication failures to its existing teardown after child cleanup, without
masking the original command failure.

`m.Cli.ProcessReadOnlyIsolation` is an immutable request. The caller supplies the
qualified Linux platform and filter architecture, the bootstrap-qualified static
Bubblewrap launcher and policy compiler, captured source/resource/metadata files,
authenticated runtime trees and files, and the complete child environment as
immutable name/value pairs. `ProcessNativeToolEvidence` is serialized inside the
existing bootstrap `WorkspaceOperationReceipt.native_tool_qualifications`; it
does not create an installation ledger. Its wrapper adds the current issuer
report snapshot and captured compiler bytes. The process owner requires exactly
one matching original evidence row, its independently elected compiler
declaration, unchanged source/installation/artifact receipts, successful native
build and ABI outcomes, and complete original syscall-denial observations.
Every required syscall must have been attempted once and returned `EACCES`.
Missing observations, a changed policy hash or an absent native provider is red.
An arbitrary file receipt or successful process exit alone is not qualification.

The existing operation report and receipt share the generic
`ProcessNativeQualificationReport` and `ProcessNativeQualificationReceipt`
declarations. Infra specializes their context, findings and outcome fields with
its domain models. The process consumer parses the original full report bytes
once, retaining foreign domain fields through the canonical JSON-value type.
Root, scope, candidate, stage, execution, exit codes, applicability, paths and
findings remain in that report; no field-dropping projection establishes trust.

Both tools must be native ELF with no interpreter and no `DT_NEEDED` libraries, matching
the declared interpreter ABI. The execution owner invokes its sealed bytes through the
same public `u.Cli.run` port (`output=BYTES`) with the original absolute deadline and an
empty replacement environment. Each source-owned symbolic syscall is one argv item;
stdout is native SDK-generated BPF, which the owner seals and passes directly to
Bubblewrap. With no arguments the static compiler emits the decimal
`seccomp_arch_native()` token and a newline for its SDK ABI probe. That probe is
distinct from the native denial observations. The policy identity hashes the
NUL-terminated ASCII argv vector; bootstrap and execution use
`u.Cli.native_process_policy_identity()` and `u.Cli.native_process_policy_arguments()`.
Compiler failure retains the original process outcome and output. Caller-supplied raw
BPF has no request field or admission route.

`src/flext_cli/config/process.yaml` owns the required symbolic network and `io_uring`
syscall denials. The typed schema preserves those immutable external syscall
obligations; they cannot be removed by configuration. The native compiler uses
libseccomp's architecture-aware symbolic rule API, including multiplexed syscall
rewriting, and never relies on a handwritten numeric syscall table.

The same config declares `compiler_resource_parts` once. Bootstrap resolves those
relative parts against the original installed RECORD of `config.Cli.name`;
each part must be nonempty, differ from `.` and `..`, and contain neither a path
separator nor a NUL character.
It does not infer a Python package name from that distribution name or consume
a checkout path. Exactly one original resource entry with verified bytes is
required. An editable installation without that resource in its RECORD is not
packaged-resource proof. The generic resource owner and the actual package
build/RECORD validation remain required before native source qualification.

The runtime reauthenticates the supplied physical identities before spawning.
Source files, runtime files, the launcher and the compiled filter use sealed
anonymous descriptors. Bubblewrap mounts those exact file bytes read-only at
their original absolute paths. Runtime trees use authenticated physical
directory descriptors and read-only mounts; they retain live backing and must
also be reauthenticated by the caller after execution before accepting an import
result. Interpreter links are retained only when their declared targets stay
within the supplied closure. Host root mounts, overlapping runtime roots and
caller-inherited file descriptors are rejected.

Bubblewrap enters explicit user, IPC, PID, network, UTS and cgroup namespaces,
disables further user namespaces, creates a terminal session, drops capabilities
and applies the required native seccomp filter before executing the command.
The child receives no ambient environment or PATH resolution, no writable host
mount, and no host device or socket mount. The executable and working directory
must belong to the declared closure. Standard input and captured output remain
the explicit process protocol.

This implementation selects Linux only. The managed native compiler provider
and its real host-escape acceptance remain required before positive isolation
can be accepted. An unsupported platform, changed input, invalid request,
unavailable kernel capability, rejected namespace or invalid seccomp policy
fails without an alternate executor or unenforced import.
Namespace isolation alone does not deny socket creation; the seccomp policy is
required. Positive acceptance must exercise the qualified launcher and policy
through the public runtime and show that filesystem, network, IPC and signal
escape attempts cannot affect the host.

## Fixture outputs

`m.Cli.ProcessFixtureIsolation` shares the qualified process closure and
grants one initially empty output tree and an optional persistent data
directory. Capture both through `u.Cli.atomic_inventory_physical_tree`.
Each directory belongs to the caller and remains disjoint from the other
directory, immutable inputs and private mounts. Fixture inputs stay outside
`/dev`, `/proc`, `/run` and `/sys`. The process owner keeps the
authenticated descriptors open and binds them only at their declared paths.

For one fixture launch, declare `runtime_tree_roots` to authenticate runtime
directories on the same descriptors used for the read-only mounts. Each root
must be absolute, physical and disjoint. Use captured `runtime_trees` when
multiple launches must verify the same tree version. The two fields are
mutually exclusive.

Use `persistent_directory` for a dedicated database directory below the
declared working directory, containing only caller-owned regular files.
The caller must retain exclusive ownership from capture through process completion.
A native SQLite child can create, replace, or remove database and WAL files
there. Capture the current directory again before a subsequent invocation.
Supply immutable inputs separately from this writable directory. Keep temporary
products in the initially empty `output_directory`.

Use `private_checkout` when the caller already owns a persistent physical
checkout that must keep its database at the working-directory root. The caller
holds its exclusive lease throughout execution and checkpoint. Declare the
original source root and the exact durable basenames. The process owner binds
the private checkout before mounting the sealed source files at their relative
paths. The source root stays outside the writable view. The backing admits only
the durable files and empty placeholders for the source mounts. An ineligible
entry fails the invocation and prevents reuse until the caller verifies the
backing again. Reports use the separate output directory.

A private checkout can also declare one `persistent_directory` directly
below its physical working directory. Capture that directory separately and
set `persistent_directory_suffix` on the checkout declaration. The directory
must be disjoint from all captured source destinations and root-level durable
files. Only owned, singly linked regular files with the declared suffix are
admitted in the child directory. Its original physical identity and shallow
inventory are checked again after the process exits.
Supply relative source arguments or absolute paths in the private checkout.
The process owner preserves argv, including configuration and test paths.

A socket-enabled fixture profile requires its own bootstrap qualification.
Its policy must permit local `AF_UNIX` communication while denying socket
creation for other domains and retaining the `io_uring` denials. A private
network namespace isolates abstract socket names. Pathname sockets require
an additional boundary because mounts, including read-only mounts, retain
their host backing.

For pathname sockets, require Landlock ABI 9 and its `RESOLVE_UNIX` scope
before executing the child. The qualification must demonstrate a successful
fixture-local connection and an `EACCES` denial for a listener outside the
Landlock domain at a pathname visible in a mounted directory. Failure to
establish that scope prevents the child from starting.
Bootstrap selects the fixture argument vector, digest and expected observations
through the CLI policy accessors with `fixture=True`. Both tool roles retain
their existing receipt provenance and must independently match the fixture
policy digest and its original probe observations.

The native option and descriptor contracts come from the
[Bubblewrap upstream source](https://github.com/containers/bubblewrap/blob/main/bubblewrap.c)
and its [security guidance](https://github.com/containers/bubblewrap/blob/main/README.md).
The pathname scope is defined by the
[Linux Landlock userspace API](https://docs.kernel.org/userspace-api/landlock.html).
The compiler follows the
[libseccomp rule API](https://github.com/seccomp/libseccomp/blob/main/doc/man/man3/seccomp_rule_add.3)
and [native BPF export contract](https://github.com/seccomp/libseccomp/blob/main/doc/man/man3/seccomp_export_bpf.3).
