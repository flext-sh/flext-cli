# Deferred placeholder binding requirements

- **Status:** Draft
- **Owner:** flext-cli
- **Decision date:** 2026-12-24
- **Target phase:** MVP
- **Shared record:**
  [PRD set, measured state and reuse matrix](https://github.com/flext-sh/flext/blob/0.12.0-dev/docs/plans/2026-12-24-runtime-configuration/00-index.md);
  this PRD is the second of four
- **Governing ADRs:**
  [ADR-005](https://github.com/flext-sh/flext/blob/0.12.0-dev/docs/architecture/adr/005-config-settings-constants-templates-schemas-ssot.md)
  (§§1 and 2: flext-cli owns config, output and template behavior),
  [ADR-018](https://github.com/flext-sh/flext/blob/0.12.0-dev/docs/architecture/adr/018-generator-declarations.md),
  [ADR-028](https://github.com/flext-sh/flext/blob/0.12.0-dev/docs/architecture/adr/028-facade-boundary-orchestrators-declarative-enforcement.md)
  (Decisions 10 and 16)

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [User stories](#user-stories)
- [Requirements](#requirements)
- [Acceptance criteria](#acceptance-criteria)
- [Success metrics](#success-metrics)
- [User journey](#user-journey)
- [Scope boundary](#scope-boundary)
- [Assumptions and risks](#assumptions-and-risks)
- [Open questions](#open-questions)
- [Approval](#approval)

<!-- TOC END -->

## Problem

Some configuration must stay as written when it is loaded, and receive its paths later:
the home of an agent, a staging tree, a test sandbox. FLEXT has no operation for that
second step, so AI Hub wrote its own, with its own check that a value can move between
homes. ADR-005 gives template and output behavior to flext-cli.

## Goals

- One operation of `u.Cli` binds a value, or a subtree, to a chosen home and to declared
  extra roots.
- The same place proves that a value is portable.
- The grammar is the one of flext-core; there is no second one.

## Non-goals

- Expansion when the configuration is loaded, required in the
  [flext-core PRD](https://github.com/flext-sh/flext-core/blob/0.12.0-dev/docs/prd/runtime-dirs-config-settings.md).
- Changes to Jinja rendering beyond the `home=` parameter of R-003.

## Users and use cases

| User                             | Need                                | Use case                                   |
| -------------------------------- | ----------------------------------- | ------------------------------------------ |
| Agent renderer of AI Hub         | One policy written in several homes | Binds the agent domain to each target home |
| Project generator of flext-infra | Paths of the project it generates   | Renders a template with `home=`            |
| Author of a test                 | Nothing written outside a sandbox   | Binds the same value to a temporary home   |

## User stories

- As a renderer, I want to choose the home when I render, so that one policy serves
  every agent.
- As a test author, I want every bound path under the sandbox, so that a test never
  touches the real home.

## Requirements

| ID    | Priority | Requirement                                                                                                                                                                                                | Phase |
| ----- | -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----- |
| R-001 | Must     | `u.Cli.bind_home(value: t.JsonValue, *, home: Path, extra: Mapping[str, str] = {}) -> r[t.JsonValue]` uses the flext-core grammar and a table built from `directories_for(home)` and `config.PLACEHOLDERS` | MVP   |
| R-002 | Must     | `u.Cli.is_portable(value: str, *, home: Path) -> bool` is true when the value is absolute or resolves under `home`                                                                                         | MVP   |
| R-003 | Must     | `u.Cli.template_render(path, context)` accepts `home=` and binds before it renders                                                                                                                         | MVP   |
| R-004 | Must     | No import of a private module of flext-core (ADR-028 Decision 10)                                                                                                                                          | MVP   |
| R-005 | Must     | `u` loads no Pydantic at import and stays below 100 new modules (ADR-028 Decision 16, R6)                                                                                                                  | MVP   |
| R-006 | Must     | Pyrefly strict is clean; a failure is loud, through `r.fail` that names the value                                                                                                                          | MVP   |

The methods join the existing parts of `u.Cli`, in one new module of `_utilities/` that
loads on first use. Every consumer reaches them as `u.Cli.*` by inheritance, with no
code:

```python
u.Cli.bind_home(config.AiHub.agents, home=target_home).unwrap()
```

AI Hub replaces its own binding and its portability check; no alias stays.

## Acceptance criteria

| ID     | Requirement  | Pass condition                                                                  |
| ------ | ------------ | ------------------------------------------------------------------------------- |
| AC-001 | R-001        | Binding to `/tmp/h` yields only paths under `/tmp/h` or absolute declared roots |
| AC-002 | R-001, R-006 | An undeclared name returns `r.fail` and names it                                |
| AC-003 | R-005        | The number of modules a fresh import of `u` loads does not change               |

R-002 and R-003 have no criterion yet. `make check` covers R-004.

## Success metrics

| Metric                                 | Numeric target | Measurement method               | Review point            |
| -------------------------------------- | -------------: | -------------------------------- | ----------------------- |
| Modules added to a fresh import of `u` |              0 | `sys.modules` in a fresh process | the pull request        |
| Own binding engines left in AI Hub     |              0 | search in its `src/`             | the migration of AI Hub |

## User journey

```mermaid
flowchart LR
    A[Value kept as written at load] --> B[Renderer chooses a home]
    B --> C[bind_home]
    C --> D[Rendered file]
    C -- undeclared name --> E[Failure that names it]
```

## Scope boundary

```mermaid
flowchart LR
    I[Binding to a home, portability check] -. excluded .-> O[Expansion at load, Jinja behavior]
```

## Assumptions and risks

| Assumption or risk                                                                                                                                                                 | Validation or response                                                        |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| `directories_for` exists in flext-core; the grammar and `PLACEHOLDERS` are still required by its PRD                                                                               | Start after they are released                                                 |
| `u` is far above the budget of R-005 today ([measured](https://github.com/flext-sh/flext/blob/0.12.0-dev/docs/plans/2026-12-24-hierarchical-reuse/plan.md#current-state-measured)) | AC-003 is checked now; "below 100" also depends on the hierarchical reuse PRD |

## Open questions

1. Binding on `FlextConfig`, in flext-core, was rejected: ADR-005 gives template and
   output behavior to flext-cli and keeps core minimal. The operator still has to
   confirm it.

## Approval

| Stakeholder    | Decision | Date       |
| -------------- | -------- | ---------- |
| FLEXT operator | Pending  | 2026-12-24 |
