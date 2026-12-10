# Migration: one command verb, `u.Cli.run`

<!-- TOC START -->

- [What to do when you upgrade flext-cli](#what-to-do-when-you-upgrade-flext-cli)
- [Equivalence](#equivalence)
- [What the codemod reports instead of guessing](#what-the-codemod-reports-instead-of-guessing)
- [Why capture is only rewritten on \*.Cli](#why-capture-is-only-rewritten-on-cli)

<!-- TOC END -->

`u.Cli.run` is the only way to execute a host process. The former variants
were thin wrappers over one engine, so each one is now a parameter of `run` and
the wrapper is gone. Nothing changed in how a process runs.

## What to do when you upgrade flext-cli

From your project root, after `make upg` brings in this flext-cli:

```bash
python -m flext_cli._codemods.unified_run --check src tests   # see what changes
python -m flext_cli._codemods.unified_run src tests           # rewrite in place
make check
```

The codemod rewrites every call it can prove, keeps your formatting, and exits
non-zero while anything is left for a person. Each `UNRECOGNIZED` line names
the file, the line and the reason. Fix those by hand with the table below,
then run `--check` again until it reports nothing.

## Equivalence

| Retired                     | Now                                          | Returns                                  |
| --------------------------- | -------------------------------------------- | ---------------------------------------- |
| `run_raw(cmd, …)`           | `run(cmd, …, check=False)`                   | `CommandOutput`, exit is data            |
| `run_checked(cmd, …)`       | `run(cmd, …, returns="ok")`                  | `bool`, a non-zero exit fails the result |
| `run_live(cmd, …)`          | `run(cmd, …, capture=False)`                 | `CommandOutput`, streams inherited live  |
| `run_bytes(cmd, …)`         | `run(cmd, …, check=False, returns="bytes")`  | `CommandBytesOutput`                     |
| `run_to_file(cmd, path, …)` | `run(cmd, …, output_file=path, check=False)` | `ProcessOutcome`                         |
| `process_start(cmd, …)`     | `run(cmd, …, returns="process")`             | `ManagedProcess`, not waited             |
| `capture(cmd, …)`           | `run(cmd, …, returns="stdout")`              | stripped stdout `str`                    |

`run(cmd)` itself is unchanged: it requires a zero exit and returns
`CommandOutput`.

The `env=` and `remove_env_keys=` shortcuts of `run_raw` duplicated fields of
`ProcessOptions`. They now go there:
`options=m.Cli.ProcessOptions(env=…, remove_env_keys=…)`. The codemod folds
them and adds `m` to the import that already brings your project's `u`.

## What the codemod reports instead of guessing

- **A bare reference** (`u.Cli.run_raw` passed as a callable, patched or
  aliased): there is no call to rewrite. Pass `u.Cli.run` and its parameters,
  or a `functools.partial` of it.
- **`env=` beside an existing `options=`**: merging two option sources is your
  decision. Move the fields into the `options` you already build.
- **A variant inside a string literal** (source code handed to a child
  interpreter): no syntax tree reaches it. Rewrite the string with the table.

## Why `capture` is only rewritten on `*.Cli`

`capture` is a common method name. The codemod rewrites it only on a `*.Cli`
receiver (or the flext-cli runner itself), so your own `capture()` methods
are never touched. The other variant names are distinctive and are rewritten
on any receiver.
