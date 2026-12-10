---
title: "wrapup"
description: "Commit and push work on an issue branch."
---

`gh tt wrapup` commits and pushes the current state of an issue branch. Use it
to save incremental work, trigger checks, or involve a responsible during
development.

```sh
gh tt wrapup "Finished the first part"
gh tt wrapup -m "Finished the first part"
gh tt wrapup "Finished the first part" -- add -A
gh tt wrapup "Stage one file" -- add -- "path with spaces"
```

The current branch must start with an issue number. If nothing is staged,
wrapup stages all changes with `git add -A`. If changes are already staged, it
commits only those changes. The issue number is appended to the commit message.
To stage explicitly, append `-- add` and Git add arguments after the message
and wrapup options. This runs even if changes are already staged, and replaces
the automatic `git add -A`. The path example above stages that path along with
any existing staged changes. If Git add fails or leaves nothing staged, wrapup
fails without committing or pushing.
After pushing, wrapup checks `RESPONSIBLES` and comments on the issue when new
responsibles need to be notified. See the [responsibles guide](./responsibles.md).

If the working directory is clean, no commit is created; an issue branch ahead
of its remote is pushed.

## Options

| Option | Description |
| --- | --- |
| `message` | Commit message, supplied as a positional argument. |
| `-m`, `--message` | Commit message instead of the positional argument. |
| `--poll`, `--no-poll` | Enable or disable polling commit statuses, overriding the configured policy. |
| `-v`, `--verbose` | Show detailed operations. |
| `-- add <args>` | Run `git add` with the supplied arguments before committing. |
| `-h`, `--help` | Show command help. |

Polling is disabled by default and can be configured with
`wrapup.policies.poll` in `.tt-config.json`. See the [workflow guide](../guide/workflow.md)
for the development cycle.
