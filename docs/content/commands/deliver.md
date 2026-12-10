---
title: "deliver"
description: "Squeeze and deliver an issue branch."
# cspell:ignore gpgsign
---

`gh tt deliver` squeezes the commits on an issue branch into a single commit
and pushes it to a `ready/<issue-branch>` branch. The squeezed commit uses the
issue title and a closing reference as its header, followed by the individual
commit messages.

```sh
gh tt deliver
```

By default, the issue branch must contain the current remote default branch;
rebase or merge it first if necessary. Delivery verifies that the squeezed
commit has the same tree as the issue branch. Uncommitted changes are not
included; staged changes are rejected by default. These checks are controlled
by the `squeeze.policies` configuration.

If Git's effective `commit.gpgsign` setting is true, the squeezed commit is
signed using Git's configured key and signing format. A signing failure stops
delivery.

When a project is configured, the issue's status is set to the configured
deliver status (`Delivery Initiated` by default). A configured ready workflow
can then run checks, fast-forward the commit to the default branch and clean up
the issue and ready branches. If checks fail, continue working on the issue
branch and deliver again. The ready branch prefix is configurable through
`deliver.policies.branch_prefix`.

## Options

| Option | Description |
| --- | --- |
| `--poll`, `--no-poll` | Enable or disable polling commit statuses, overriding the configured policy. |
| `-v`, `--verbose` | Show detailed operations. |
| `-h`, `--help` | Show command help. |

Polling is disabled by default and can be configured with
`deliver.policies.poll` in `.tt-config.json`. See the [workflow guide](../guide/workflow.md)
for the development cycle.
