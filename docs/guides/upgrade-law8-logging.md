# Upgrade: one logging surface (Law 8)

<!-- TOC START -->

- [Who must act](#who-must-act)
- [Rewire in one pull request](#rewire-in-one-pull-request)
- [Replacement table](#replacement-table)
- [Choosing the severity](#choosing-the-severity)
- [Done](#done)

<!-- TOC END -->

## Who must act

Every project that depends on `flext-cli` and moves to the `0.12.0-dev` tip, including
projects outside the FLEXT workspace (for example cosmos-docgen, cosmos-recon,
ai-hub, datacosmos and cosmos-main). The rewire is mechanical; do it in the same pull
request that moves the pin, never across two.

## Rewire in one pull request

1. `make check` — regenerates the managed `Makefile`. The host-admission section no
   longer wraps any recipe in `systemd-run --user` (operator order 2026-12-08: doing it
   is a grave offense). `grep -c systemd-run Makefile` must print `1`: the line that
   states the prohibition.
2. `make upg` — only after `make check`. The check regenerates `pyproject.toml` from the
   new `flext-infra`; an upgrade run before it pins `uv.lock` against the old
   manifest and leaves Git dependency SHAs disagreeing between the two files.
3. Apply the [replacement table](#replacement-table) to `src/`, `scripts/`, `tests/`,
   `examples/` and `docs/`.
4. If `config/codegen.yaml` declares
   `make.admission.overrides.<verb>.memory_limit_gb`, delete the key: it no longer
   exists, because nothing applies a cgroup memory bound anymore.
5. `make tests`, then the pull request, green CI and land.

## Replacement table

| Before                                                       | After                               |
| ------------------------------------------------------------ | ----------------------------------- |
| `u.Cli.logging(msg, level=c.LogLevel.DEBUG, ...)`            | `u.debug(msg, ...)`                 |
| `u.Cli.logging(msg, level=c.LogLevel.INFO, ...)` or no level | `u.info(msg, ...)`                  |
| `u.Cli.logging(msg, level=c.LogLevel.WARNING, ...)`          | `u.warning(msg, ...)`               |
| `u.Cli.logging(msg, level=c.LogLevel.ERROR, ...)`            | `u.error(msg, ...)`                 |
| `u.Cli.logging(msg, level=c.LogLevel.CRITICAL, ...)`         | `u.fatal(msg, ...)`                 |
| `u.Cli.logging(msg, level=<variable>, ...)`                  | `u.log(msg, level=<variable>, ...)` |
| `logging.getLogger(...)` / a module-level stdlib logger      | `u.<severity>(...)`                 |

`u.Cli.logging` was an alias of Core's `u.log` and is gone. Core owns logging; `u`
reaches it through its MRO, so no import changes. A logger that a service receives as
an injected port stays a port: only allocated loggers move to `u`.

`u.Cli.info/warning/error/debug/fatal` are not logging. They print one text line to
the terminal and keep their own output contract; this upgrade does not touch them.

## Choosing the severity

Pick the level by what happened to the action, never by how bad the message reads:

| Level       | When                                         |
| ----------- | -------------------------------------------- |
| `u.trace`   | high-volume detail, opt-in                   |
| `u.debug`   | diagnostic detail                            |
| `u.info`    | the normal, informative event                |
| `u.warning` | an anomaly with no impact on the result      |
| `u.error`   | a failure a declared rule recovered from     |
| `u.fatal`   | the action aborts, with no safe continuation |

## Done

- `grep -rn "Cli\.logging" src scripts tests examples docs` prints nothing.
- `grep -c systemd-run Makefile` prints `1`.
- `make check` reaches its fixed point (`written_files=0`) and `make tests` passes.
