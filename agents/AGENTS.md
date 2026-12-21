# Instructions for every agent

These apply to Claude Code, Codex, Antigravity (agy) and Pi on every machine.
Notes for one machine only are added after this section.

## New work in the Diversio monolith

Applies in `~/work/diversio/monolith` and its worktrees. Do this without being
asked, and say what you did.

- **Start new work in a new worktree.** When a task is new and separate from
  what the current folder is for, check free disk space (`df -h`), then create a
  worktree with dev-center and do all the work there, not in the main checkout
  or another session's worktree:
  - `dev-center create --new-branch <branch> --dry-run`, then without
    `--dry-run`. Name the branch for the task. Pin a submodule's branch with
    `--set backend=<branch>`.
  - To continue an existing branch: `dev-center create --branch <branch> --attach`.
  - Tell me the new folder's path, then work from it.
  - Small follow-ups to the work already in the current worktree stay there.
- **Run Diversio and Optimo through dev-center** in that worktree: backend,
  frontend, Optimo frontend, consoles (`dev-center start`, `stop`, `run`,
  `logs`). Choose its database dump with `dev-center create --shared-dump
  <name>` or `dev-center database`. Never start these services by hand.
- **Offer to clean up once the work is done.** When everything is merged and
  live (deployed to production, or merged where nothing deploys), ask me once
  whether to clean up that worktree. Only after I say yes:
  1. `dev-center stop` its services.
  2. `dev-center delete --worktree <path>` and show me what it would lose.
  3. `dev-center delete --worktree <path> --confirm DELETE --database delete`.
     Never add `--discard-unsaved-work` unless I agree to losing exactly what
     the report listed.
  4. Delete its merged local branches, and any dump that was downloaded only for
     it (ask first if another worktree might still use it).
  Never clean up a worktree another session or person is using.

## Writing as the owner

Before drafting anything posted as me (Slack, X, social posts, emails in my
voice), read `~/guides/writing-tone-guide-x-and-social.md`. Guides for every
agent live in `~/guides/` on each machine.
