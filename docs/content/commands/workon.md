---
title: "workon"
description: "Start or resume work on an issue."
---

`gh tt workon` starts work on an issue in the current repository. It checks out
an existing issue branch if one is available locally or remotely; otherwise it
creates a branch from the default branch. The branch name starts with the issue
number.

```sh
gh tt workon -i 23
gh tt workon -t "Correct some spelling"
```

Use `-i` for an existing issue or `-t` to create a new issue and start work on
it. By default, the issue is assigned to you. When a project is configured,
the issue is added to it and its status is set to the configured workon status
(`In Progress` by default).

## Options

| Option | Description |
| --- | --- |
| `-i`, `--issue` | Work on an existing issue by number. |
| `-t`, `--title` | Create an issue with this title and work on it. |
| `--type` | Set an issue type label. |
| `-b`, `--body` | Add a comment to the issue. |
| `-r`, `--reopen` | Reopen a closed issue; requires `--issue`. |
| `--assign`, `--no-assign` | Enable or disable assignment to yourself; assignment is enabled by default. |
| `-v`, `--verbose` | Show detailed operations. |
| `-h`, `--help` | Show command help. |

For the complete development cycle, see the [workflow guide](../guide/workflow.md).
