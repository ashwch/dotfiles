# Syncing and private files

## Syncing

`dotfiles-sync` pulls `main` every 10 minutes on each machine (launchd on macOS,
a systemd user timer on Linux). Most configs are links into this repo, so
pulling applies them. It then rebuilds the agent instructions and restores new
guides.

```bash
dotfiles-sync install    # once per machine; setup.sh does it on a Mac
dotfiles-sync status     # the last result
dotfiles-sync            # sync now
```

It never overwrites local work. It stops and says why when the clone is on
another branch, has its own commits on `main`, or has edits the update would
touch. A new shell shows a warning until that is fixed.

Claude Code edits `.claude/settings.json` itself, so local changes to that one
file don't stop an update: they are kept on top of it. To share them with the
other machines, commit them through a pull request.

## Private files

This repo is public, so anything with host names, work paths or tokens is stored
only as encrypted `*.sops` files, using [sops](https://github.com/getsops/sops)
and one [age](https://github.com/FiloSottile/age) key. The key lives at
`~/.config/sops/age/keys.txt` and in 1Password. **Without it these files can't
be read, so keep the 1Password copy.**

| What | Stored in | Command | Restored by syncing? |
| --- | --- | --- | --- |
| Agent instructions | `private/agents.md.sops` | `agent-instructions` | Yes |
| Agent guides (`~/guides`) | `private/guides.tar.gz.sops` | `guides` | Yes |
| SSH, npm, Codex and work shell configs | `private/*.sops` | `private-configs` | No |
| Server runbook | `private/xonix/` | [`xonix-bundle`](../private/xonix/README.md) | No |
| Environment secrets | `.secrets.yaml` | `secrets`, then `refresh-secrets` | No |

### Agent instructions

Every agent's global instructions are built from the shared file, `agents/pi.md`
(Pi only) and `~/.config/agents/local.md` (this machine only, never synced).

```bash
agent-instructions show > /tmp/agents.md   # then edit it
agent-instructions save /tmp/agents.md     # encrypt and rebuild
```

Commit the result through a pull request.

### Guides

```bash
guides status    # what differs from the saved copy
guides save      # after editing; then open a pull request
guides restore   # syncing does this too
```

### Private configs

These are copied into place, not linked. The list is at the top of
[`bin/private-configs`](../bin/private-configs).

```bash
private-configs status    # what changed since the last save
private-configs save      # encrypt the changes
private-configs restore   # new Mac; setup.sh does it
```

The saved copies are the Mac's. Don't run `save` on a server that has its own
versions, or they will replace the Mac's.

## Guard against killing other programs

`bin/kill-guard` makes Claude Code refuse shell commands that kill a program's parent, everything found by a name
search, or the whole login session. The shared Claude settings turn it on. A machine with its own
`~/.claude/settings.json` needs the same `PreToolUse` entry added once. The rule for all agents is in the shared
agent instructions.
