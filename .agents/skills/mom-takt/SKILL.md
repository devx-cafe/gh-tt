---
description: Work on issues using the TakT trunk-based development workflow, including issue branches, wrapup, human-led delivery, and the ready quality gate. Use when starting, updating, or handing off work in a TakT repository.
metadata:
  github-path: skills/mom-takt
  github-ref: refs/heads/main
  github-repo: https://github.com/mindovermachine-dev/how-we-work
  github-tree-sha: adfdb0e420b8339bd5f371311ff45b3d3e98e1ec
  mom-kind: workflow
name: mom-takt
---

<!-- cspell:ignore responsibles takt workon wrapup -->

# TakT development workflow

TakT is an issue-driven, trunk-based workflow. `main` is the single long-lived,
shippable trunk; development takes place on short-lived branches. Pull requests
are optional integration surfaces, not the normal delivery mechanism or a
required quality gate.

Consult the current [`gh-tt` workflow
guide](https://github.com/devx-cafe/gh-tt/blob/main/docs/content/guide/workflow.md)
and command documentation. Check the repository's existing instructions,
TakT configuration, workflows, working tree, branch, and issue context before
acting. Preserve unrelated work and never rewrite history or change branches
when doing so would overwrite it.

When issue exploration is useful or requested, use the optional `mom-ferc`
skill to shape the issue with the human before starting implementation.
Publishing an issue does not itself authorize work or delivery.

## Work on an issue

- Work in the repository containing the issue. For cross-repository work, use
  a separate issue and short-lived branch in each repository.
- With authorization to start the issue, use `gh tt workon -i <issue>` to
  create or resume its issue branch. This may assign the issue and update its
  project status. Use `--no-assign` when assignment should not be changed.
- Make focused changes, run the applicable checks, and report results.
  Engage the relevant `RESPONSIBLES` during development as the project
  requires; their involvement is mentorship, not a mandatory PR approval.
- Maintain the decision log described below during issue work.
- When authorized to commit and push, `gh tt wrapup` saves progress on the
  issue branch and may notify responsibles. It stages all changes when
  nothing is already staged; inspect the worktree first, or use its explicit
  `-- add` form to stage only intended paths. Preserve existing staged work.

## Decision log

Maintain `.issues/ISSUE-decision-log.md`, replacing `ISSUE` with the issue
number. Create it when the first consequential decision is made, and append
decisions as work proceeds. Preserve any existing log, and keep separate logs
for issues in different repositories.

Record choices that affect scope, behavior, trade-offs, or delivery, not a
transcript of routine actions. Give each decision a heading and use this format:

```markdown
- **Decision-maker:** Human or agent
- **Decision:** What was decided
- **Rationale:** Why
- **Previous approach:** When applicable
- **Alternative:** When applicable
```

Include relevant consequences and supporting references when available.
For the decision-maker, include the human's GitHub handle or the agent's model
when known. Identify uncertain or reconstructed rationale; do not guess
identities or models, invent facts, or include secrets or unnecessary private
session contents.

Before an authorized wrapup, inspect the index and working tree. Keep the log
out of the commit: use `gh tt wrapup` with explicit `-- add` arguments that
select intended files individually, not directories or broad pathspecs, and
verify that the log is not already staged. Do not silently unstage existing
work; if the log is staged, stop and resolve that with its owner. Do not run
wrapup without authorization.

After each successful wrapup, publish the log to its issue:

```sh
gh issue comment ISSUE --body-file .issues/ISSUE-decision-log.md
```

Replace both occurrences of `ISSUE` with the issue number. Only remove the
local log after confirming the comment was recorded successfully. If work
continues, start a new log for the next wrapup. If there is no log, do not
post an empty comment.

If publication fails, report the error and retain the log for retry.

## Human-led delivery

By default, the human runs `gh tt deliver`; do not run it, trigger an
equivalent delivery, or create a release unless explicitly requested. Hand off
the repository, issue, branch, checks, and any remaining blockers.

Delivery squeezes the issue branch into one commit on a `ready/**` branch.
The configured ready workflow runs quality gates and, if successful, can
fast-forward the trunk and clean up branches and the issue. This behavior
depends on the repository's actual workflows, permissions, secrets, and branch
policies; verify them rather than assuming delivery or cleanup succeeded.
Failed checks require further work and another delivery. Do not push directly
to trunk or bypass a failed gate.

If GitHub's agent integration creates a PR or a `copilot/*` branch, do not
merge the PR as the default path. Identify the resulting branch and consult
the maintainer about bringing the work onto an issue branch that TakT can
deliver. Some repositories have an optional `pr-to-ready` workflow; approving
or triggering it may initiate delivery, so do not do so without explicit
authorization. Do not assume a cloud agent can reuse a pre-created issue
branch or suppress an automatically created PR; verify the chosen entry point.

## Repository setup

The shared `init-takt-devcontainer` setup provides the TakT dev container,
checks, hooks, and workflow templates. Inspect the repository's actual
configuration before relying on them. In particular:

- The issue-branch workflow runs development checks; the ready-branch workflow
  runs the delivery gate and can advance trunk.
- The main and semantic-version workflows may contain project-specific
  deployment placeholders. Do not claim a deployment is configured until it
  is implemented and verified.
- The supplied ready workflow expects `READY_PUSHER` to be configured
  securely. Never put credentials in the repository or ask a user to reveal
  them in chat.
- The optional PR-to-ready workflow is a compatibility path, not a prerequisite
  for TakT. Treat any automated transition to `ready/**` as delivery.

Use the project's InSitu checks for the same quality gates across environments.
If a command, permission, workflow, or required service is missing, report
the blocker rather than silently replacing the TakT process.
