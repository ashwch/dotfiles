# AGENTS.md

> Context for AI coding assistants (Claude Code, Cursor, Copilot, etc.)

## Overview

Development setup shared by a Mac and a Linux server: shell, terminals (Rex, Ghostty/cmux, tmux), coding agents and encrypted private files. `bin/dotfiles-sync` applies `main` on every machine every 10 minutes, so a merged change reaches both systems: keep shared files working on macOS and Linux. The Brewfile serves both; `setup.sh` is for macOS only.

Keep `README.md` a short front page. Details belong in `docs/`: `TERMINALS.md` (shortcuts), `SYNC_AND_PRIVATE_FILES.md` (syncing, encryption, agent instructions), `INSTALLING.md` (where each kind of tool comes from) and `NODE_TOOLCHAIN.md`.

## Architecture

### Terminals

Rex is configured in `.config/rex/init.lua` with the same `Ctrl-a` keys as tmux.

Both Ghostty and cmux (libghostty-based) read the same config (`~/.config/ghostty/config`):

```
Ghostty (tabs/windows/panes) → Shell
cmux (workspaces/tabs/panes) → Shell
```

- **Panes**: Cmd+D, Cmd+W etc. use native pane management in both terminals
- **tmux**: Optional — run `tmux-session` for session persistence, use Ctrl-a prefix for tmux panes

**Key files:**
| File | Purpose |
|------|---------|
| `.config/ghostty/config` | Shared config (read by both Ghostty and cmux) |
| `.tmux.conf` | tmux bindings, Gruvbox theme |
| `bin/tmux-session` | Smart session launcher with fzf (run manually) |

**tmux session picker** (`tmux-session`):
1. Run `tmux-session` in any terminal tab
2. fzf shows existing sessions + working directories
3. Select session, type new name, or Ctrl-f for zoxide directory picker
4. Sessions named `dirname-hash` (hash for worktree uniqueness)

**tmux plugins (via TPM):**
| Plugin | Purpose | Shortcut |
|--------|---------|----------|
| extrakto | Copy visible text with fzf | `Ctrl-a Tab` |
| thumbs | Copy with quick hints | `Ctrl-a Space` |
| fzf-url | Open URLs with fzf | `Ctrl-a u` |

### Shell & Tools

| Category | Tools |
|----------|-------|
| Shell | ZSH (~50ms startup), Starship prompt (Gruvbox) |
| Python | UV, auto-uv-env (auto-activates venv from pyproject.toml) |
| Node.js | Standalone pnpm + pnpm runtime-managed Node.js |
| CLI | eza, zoxide, ripgrep, fd, bat, fzf, [wt](https://github.com/ashwch/wt) |
| Secrets | SOPS + age (encrypted, cached 5min) |

### Performance Targets

| Metric | Target | Current |
|--------|--------|---------|
| Shell startup | < 60ms | ~50ms |
| Cold cache startup | < 100ms | ~95ms |
| Secrets overhead | < 10ms | 5-7ms |

### Design Principles

1. **Lazy loading where useful** — completions and optional tools load on-demand
2. **Conditional config** — Tools only configured if installed
3. **Minimal frameworks** — No Oh-My-Zsh, only essential tmux plugins
4. **Symlink-based** — Easy updates, timestamped backups

## File Structure

```
dotfiles/
├── .zshrc                    # Shell config (aliases, functions, tools)
├── .tmux.conf                # tmux configuration
├── .gitconfig                # Git settings
├── bin/
│   └── tmux-session          # Session launcher (fzf + zoxide)
├── .config/
│   ├── ghostty/config        # Terminal config (Ghostty/cmux)
│   ├── rex/init.lua          # Rex keys + agent resume trust rules
│   ├── gh/config.yml         # GitHub CLI settings (never hosts.yml)
│   ├── btop/btop.conf        # btop
│   └── starship.toml         # Prompt theme
├── .gemini/settings.json     # Gemini CLI settings (never oauth/account files)
├── agents/pi.md              # Pi-only agent rules; shared ones are private/agents.md.sops
├── bin/agent-instructions    # Builds every agent's global instructions (show / save)
├── private/*.sops            # Encrypted private configs (see below)
├── bin/dotfiles-sync         # Pull and apply main every 10 minutes on each machine
├── bin/guides                # ~/guides, encrypted as private/guides.tar.gz.sops
├── bin/agent-usage           # Plan usage left for Claude, Codex, agy and Pi on this machine
├── bin/which-device         # Which device a Rex tab is used from; Claude Code gets it with every message
├── bin/send-to-samsung      # Photos and files to the Android phone (adb), into an album Google Photos can back up
├── private/xonix/            # Encrypted remote dev server runbook (README.md explains)
├── .claude/                  # Claude Code settings
├── Brewfile                  # Dependencies
├── setup.sh                  # One-command install
└── AGENTS.md                 # This file
```

## Development Patterns

### Python (UV + auto-uv-env)

Auto-activates venv on `cd` into Python projects:

```bash
cd /path/to/python-project/
# 🚀 Activated Python environment (Python 3.11.5)
```

Reads `requires-python` from `pyproject.toml`. First visit creates venv (~1-5s), subsequent visits ~5-10ms.

**Environment variables:**
- `AUTO_UV_ENV_QUIET=1` — Suppress output
- `AUTO_UV_ENV_DEBUG=1` — Debug logging

### Node.js (pnpm-managed)

Standalone pnpm is installed from `get.pnpm.io`, and Node.js is installed/switched with `pnpm runtime set node lts -g`.

```text
.zshenv owns PATH
  -> PNPM_HOME=$HOME/.local/share/pnpm
  -> PNPM_HOME/bin comes before Homebrew paths
  -> node/pnpm resolve to pnpm-managed binaries
```

Local standards for future changes:
- Do not add `brew "node"`, `brew "pnpm"`, or `brew "nvm"`.
- Keep pnpm PATH setup in `.zshenv`, not a generated installer block in `.zshrc`.
- Use `pnpm runtime set node <version> -g` for Node changes.
- Keep npm/yarn muscle-memory aliases as aliases to pnpm commands only: `nr` (`pnpm run`), `nd` (`pnpm dev`).
- See `docs/NODE_TOOLCHAIN.md` before changing Node setup.

### Git

Conventional commits. Common aliases: `gs` (status), `gp` (push), `gpoh` (push origin HEAD), `gmo` (merge origin).

## Common Commands

```bash
# Performance testing
time zsh -i -c exit

# Add a tool: see docs/INSTALLING.md. Edit the Brewfile by hand, never with `brew bundle dump`
brew bundle --file ~/dotfiles/Brewfile

# tmux sessions
tmux-session                     # Interactive session picker
tmux ls                          # List sessions
tmux attach -t <name>            # Attach
tmux kill-session -t <name>      # Kill

# Git worktree dashboard
wt                               # Browse worktrees from $PWD
wt /path/to/repo                 # Explicit repo path

# Update dotfiles
./scripts/update-dotfiles
```

## Maintenance

When adding new tools:
1. Measure startup impact: `time zsh -i -c exit`
2. Use conditional loading: `command -v tool &>/dev/null && ...`
3. Install and record it as `docs/INSTALLING.md` says
4. Test that missing tools don't break config

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Slow startup | Profile with `zsh -x`, check lazy loading |
| Missing tool errors | Run `setup.sh`, check Brewfile |
| Broken symlinks | Re-run `setup.sh` (creates backups) |
| tmux not found | Check `/opt/homebrew/bin/tmux` exists |