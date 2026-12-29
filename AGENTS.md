# AGENTS.md — flext-cli

Law: `~/.agents/rules/law.md`. Workspace contract: the branch-matched
[FLEXT root](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md)
(`../AGENTS.md` inside the workspace). This file holds only this package's facts.

**Package:** `flext_cli` · ~17.3k src LOC · deps: `flext-core`

## Overview

Developer CLI and SSOT for 11 CLI-adjacent domains consumed workspace-wide via MRO
(`Toml, Yaml, Csv, Json, Xlsx, Cli, Tui, Run, Dag, Templates, Workflow`). Wraps
typer/click/rich + serialization + templating + workflow/DAG.

## Structure

```text
src/flext_cli/
├── api.py base.py services/          # FlextCli facade + service base
├── _utilities/                       # domain engines (toml/yaml/template/xlsx/…)
├── vendor/                           # vendored docx/ + pptx/ (not first-party)
├── constants.py typings.py protocols.py models.py utilities.py
└── _constants/ _typings/ _protocols/ _models/
```

Domains are nested MRO namespaces under `Cli` (`m.Cli.*`, `u.Cli.*`, …), not 11
top-level dirs.

## Code Map

| Symbol            | Kind  | Location                 | Role                               |
| ----------------- | ----- | ------------------------ | ---------------------------------- |
| `FlextCli`        | class | `api.py`                 | public facade (`.execute`)         |
| `FlextCliModels`  | class | `models.py`              | nested `Cli` model facade          |
| `template_render` | func  | `_utilities/template.py` | jinja render (typed context → `r`) |

## Conventions (specific to this package)

- Consume CLI domains via MRO (`m.Cli.Toml*`, `u.Cli.Toml*`, …) — never fork locally;
  extend the owning domain here.
- Domain-first naming: `yaml_read_files`, `TomlPhaseConfig`, `CSV_DEFAULT_DELIMITER`.
- `u.Cli.render_template` / `config_load` / `yaml_validate_schema` back ADR-005 config
  SSOT.
- Do not create parallel domain APIs; `vendor/` stays a separate vendored surface.
- Config/settings canonical pattern: ADR-005 (SSOT) and ADR-024 (DI config contract).
- CLI logging consumes Core's elected options model through `u.logging_options()`;
  the injected `structlog_options` port carries `p.StructlogOptions` directly.
  Model fields must not shadow utility accessors in the service MRO: Pydantic
  reads inherited attributes when electing field defaults. A bound accessor is
  not a logging configuration value.
- Runtime composition retains the concrete environment, spawn, wait and output
  adapters that connect its process components to the single native runtime.
  Type-checking declarations do not supply executable implementations.
- Binary capture returns its validated state and receipt through the generic
  `r.ok` factory and the declared `p.Result` payload contract. It does not
  specialize a Pydantic result class for every read or copy the captured bytes.
  Physical authentication, receipt identity and failure propagation stay with
  the existing reader.
- YAML extraction preserves strict parse/read/write methods alongside round-trip
  editing; missing files and invalid content remain failures.
- Codemod governance (ast-grep + make mod): ADR-014.

## Commands

Run from the workspace root (selector-free; the root dispatcher routes to every
member — `PROJECT=` is not a root Make variable):

```bash
make check
make tests
```
