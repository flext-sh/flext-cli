# PRD: deferred placeholder binding and portable rendering

<!-- TOC START -->

- [Problem](#problem)
- [Goals](#goals)
- [Non-goals](#non-goals)
- [Users and use cases](#users-and-use-cases)
- [Requirements](#requirements)
- [Proposed design](#proposed-design)
- [Migration](#migration)
- [Acceptance criteria](#acceptance-criteria)
- [Assumptions and risks](#assumptions-and-risks)
- [PRD set](#prd-set)
- [References](#references)

<!-- TOC END -->

- **Status:** Draft
- **Owner:** flext-cli
- **Decision date:** 2026-12-24
- **Base:** `0.12.0-dev` at `f7c6e87`
- **Governing ADRs (flext-sh/flext):** ADR-005 §1–2 (flext-cli is the universal owner of
  config, output and template behavior), ADR-018, ADR-028

## Problem

Some config domains must stay verbatim at load and be bound later against a chosen root:
a target agent home, a staging tree, a test sandbox. ai-hub does this with its own
`AiHubConfigEnv.expand_text` and a `_portable_root` check. Under ADR-005 this is
template and output behavior, so it belongs to flext-cli.

## Goals

One `u.Cli` API that binds a verbatim value or subtree to
`settings.directories_for(home)` plus declared extra roots, and proves portability,
reusing the flext-core grammar.

## Non-goals

- Ingress expansion at config load (flext-core PRD).
- Changes to Jinja rendering beyond the `home=` hook in FR-3.

## Users and use cases

Renderers that project one policy into several homes (ai-hub agent renderers,
flext-infra project generators, test sandboxes).

## Requirements

- FR-1 `u.Cli.bind_home(value: t.JsonValue, *, home: Path, extra: Mapping[str, str] =
  {}) -> r[t.JsonValue]`, using the flext-core grammar and a table built from
  `directories_for(home)` plus `config.PLACEHOLDERS`.
- FR-2 `u.Cli.is_portable(value: str, *, home: Path) -> bool`: true when absolute or
  resolving under `home`.
- FR-3 `u.Cli.template_render` (today `template_render(path, context)` in
  `_utilities/template.py`) accepts `home=` and binds before rendering.
- NFR-1 No import of flext-core private modules (ADR-028 Decision 10).
- NFR-2 `u` stays Pydantic-free at import and below 100 new modules (ADR-028 Decision 16
  R6).
- NFR-3 pyrefly strict; fail loud with `r.fail` naming the value.

## Proposed design

Methods are added to the existing `FlextCliUtilities` part family inside `class
Cli(...)`. Every downstream facade (`FlextInfraUtilities`, `AiHubUtilities`) reaches
them as `u.Cli.*` through MRO with zero code. Lazy: one new part module under
`_utilities/`, loaded on first use of `u.Cli.bind_home` (ADR-018).

Consumer example: `u.Cli.bind_home(config.AiHub.agents, home=target_home).unwrap()`.

## Migration

ai-hub replaces its `expand_text` callers and `_portable_root`; no alias.

## Acceptance criteria

- AC-1 Binding to `/tmp/h` yields only paths under `/tmp/h` or absolute declared roots.
- AC-2 An undeclared name returns `r.fail` naming it.
- AC-3 The fresh-import module count of `u` is unchanged.

## Assumptions and risks

- Depends on the flext-core PRD for the grammar, `directories_for` and `PLACEHOLDERS`.
- Alternative rejected: binding on `FlextConfig` in flext-core. ADR-005 assigns template
  and output behavior to flext-cli and keeps core runtime-minimal. Confirm with the
  operator.

## PRD set

This PRD is one of four that organize the same capability by owning library, lowest
layer first. Implementation order follows the table.

| Order | Repository           | PRD                                        | Scope                                                                              |
| ----- | -------------------- | ------------------------------------------ | ---------------------------------------------------------------------------------- |
| 1     | flext-sh/flext-core  | `docs/prd/runtime-dirs-config-settings.md` | XDG directories, config layers, ingress `${…}` expansion, config/settings contract |
| 2     | flext-sh/flext-cli   | `docs/prd/deferred-binding.md`             | Deferred binding of verbatim values to a chosen home; portability check            |
| 3     | flext-sh/flext-infra | `docs/prd/hierarchy-enforcement.md`        | Generated MRO facades, lazy wiring, upstream-ownership and budget gates            |
| 4     | datacosmos-br/ai-hub | `docs/prd/declare-only-runtime-config.md`  | First consumer: delete re-derivations, keep declarations only                      |

The research evidence for the whole set is in `docs/prd/README.md` of each repository
carrying a PRD of the set.

## References

- flext-sh/flext ADR-005 §2 "Across packages".
- `src/flext_cli/_utilities/template.py` (`FlextCliUtilitiesTemplate.template_render`).
- ai-hub `src/ai_hub/_utilities/config.py` (`expand_text`),
  `src/ai_hub/_models/_config/host_runtime.py` (`_portable_root`).
- Evidence: `docs/prd/README.md` §11–§12.
