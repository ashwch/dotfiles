# Dotfiles

> Opinionated macOS development environment with Ghostty/cmux terminal setup.

Fast shell startup (~50ms), modern CLI tools, and keyboard-driven workflows.

## Highlights

- **Dual Terminal** — Ghostty and cmux share the same config with native pane management
- **Optional tmux** — Run `tmux-session` for session persistence, use prefix keys for tmux panes
- **Native Shortcuts** — Cmd+D, Cmd+W use native panes in both Ghostty and cmux
- **Fast Shell** — Lazy loading, conditional configuration, ~50ms startup
- **Modern Tools** — eza, zoxide, ripgrep, fd, bat, fzf, wt, starship
- **Python/Node Ready** — UV + auto-uv-env, pnpm-managed Node.js

---

## Quick Start

```bash
git clone https://github.com/ashwch/dotfiles ~/dotfiles
cd ~/dotfiles && ./setup.sh
```

---

## Terminals

### Ghostty / cmux

Both terminals read the same `~/.config/ghostty/config`. Pane management uses native shortcuts.

| Shortcut | Action |
|----------|--------|
| `Cmd+D` | Split right |
| `Cmd+Shift+D` | Split down |
| `Cmd+Option+Arrow` | Navigate panes |
| `Cmd+Ctrl+Arrow` | Resize panes |
| `Cmd+W` | Close pane |
| `Cmd+Shift+Enter` | Toggle zoom |
| `Cmd+T` | New tab |
| `Cmd+N` | New window/workspace |

### tmux (optional)

Run `tmux-session` to start a tmux session with the fzf picker. Inside tmux, use prefix keys:

| Shortcut | Action |
|----------|--------|
| `Ctrl-a \|` | Split right |
| `Ctrl-a -` | Split down |
| `Ctrl-a h/j/k/l` | Navigate panes |
| `Ctrl-a H/J/K/L` | Resize panes |
| `Ctrl-a x` | Close pane |
| `Ctrl-a z` | Toggle zoom |
| `Ctrl-a d` | Detach |

**tmux plugins (via TPM):**

| Shortcut | Plugin | Action |
|----------|--------|--------|
| `Ctrl-a Tab` | extrakto | Copy any visible text with fzf |
| `Ctrl-a Space` | thumbs | Copy with quick hints |
| `Ctrl-a u` | fzf-url | Open URLs with fzf |

---

## What's Included

### Shell

- **zsh** with optimized startup
- **Starship** prompt (Gruvbox theme)
- **100+ aliases** with reminder system
- **zoxide** for smart directory jumping

### Development

| Language | Tools |
|----------|-------|
| Python | UV, auto-uv-env (auto-activates venv) |
| Node.js | Standalone pnpm + pnpm runtime-managed Node.js; npm/yarn muscle-memory aliases route to pnpm |
| Git | Comprehensive aliases (`gs`, `gp`, `gpoh`, `gmo`), `wt` worktree dashboard |

#### Node.js: pnpm-managed runtime

First-principles model:

```text
standalone pnpm installer
  -> installs pnpm in ~/.local/share/pnpm/bin
  -> pnpm runtime installs Node
  -> .zshenv puts ~/.local/share/pnpm/bin first on PATH
```

This keeps Node reproducible without Homebrew Node, Homebrew pnpm, or nvm. The npm/yarn aliases are only shortcuts for old habits; they run pnpm commands.

```bash
ni                  # pnpm install
nr build            # pnpm run build
nd                  # pnpm dev
pnpm runtime set node lts -g
```

See [`docs/NODE_TOOLCHAIN.md`](docs/NODE_TOOLCHAIN.md) for the full mental model, verification commands, and troubleshooting notes.

### CLI Tools

| Instead of | Use |
|------------|-----|
| `ls` | `eza` (icons, git status) |
| `cd` | `zoxide` (frecency-based) |
| `grep` | `ripgrep` (faster) |
| `find` | `fd` (intuitive) |
| `cat` | `bat` (syntax highlighting) |

---

## Installation

### Automated (Recommended)

```bash
git clone https://github.com/ashwch/dotfiles ~/dotfiles
cd ~/dotfiles
./setup.sh
```

The script installs dependencies, creates backups, and symlinks configs.

### Manual

```bash
# Clone
git clone https://github.com/ashwch/dotfiles ~/dotfiles

# Install tools
brew install tmux fzf zoxide eza ripgrep fd bat starship
brew install ashwch/tap/auto-uv-env ashwch/tap/wt

# Install standalone pnpm and Node.js via pnpm runtime before symlinking .zshrc
export PNPM_HOME="$HOME/.local/share/pnpm"
curl -fsSL https://get.pnpm.io/install.sh | env PNPM_VERSION=11.1.3 PNPM_HOME="$PNPM_HOME" SHELL=/bin/zsh sh -
export PATH="$PNPM_HOME/bin:$PATH"
pnpm runtime set node lts -g

# Symlink
ln -sf ~/dotfiles/.zshenv ~/.zshenv
ln -sf ~/dotfiles/.zshrc ~/.zshrc
ln -sf ~/dotfiles/.tmux.conf ~/.tmux.conf
ln -sf ~/dotfiles/.gitconfig ~/.gitconfig

# Config directories
mkdir -p ~/.config/ghostty
ln -sf ~/dotfiles/.config/ghostty/config ~/.config/ghostty/config
ln -sf ~/dotfiles/.config/starship.toml ~/.config/starship.toml
```

---

## File Structure

```
dotfiles/
├── .zshrc                  # Shell configuration
├── .tmux.conf              # tmux configuration
├── .gitconfig              # Git aliases and settings
├── bin/
│   ├── tmux-session        # Smart session launcher
│   └── code                # VS Code-compatible shim -> zed
├── .config/
│   ├── ghostty/config      # Terminal config (Ghostty/cmux)
│   ├── zed/                # Zed editor configuration
│   │   ├── settings.json   # Zed editor settings
│   │   └── keymap.json     # Zed keybindings
│   └── starship.toml       # Prompt theme
├── Brewfile                # Dependencies
└── setup.sh                # One-command install
```

---

## Customization

### Machine-Specific Settings

Create `~/.zshrc.work` — automatically sourced if present (synced encrypted via `bin/private-configs`).

For settings that belong to one machine only (for example a Linux server's `EDITOR`, `BROWSER` or Linux-only aliases), create `~/.zshrc.local`. It is never synced or saved, and `.zshrc` loads it last so it overrides everything above.

### Secrets

Uses SOPS + age for encrypted secrets in `.secrets.yaml`.

```bash
refresh-secrets  # Rebuild cache
```

### Keeping every machine in sync

Every machine with a clone (the Mac, the Linux server, any other) pulls `main`
every 10 minutes and applies it, so a change merged from one machine reaches
all of them. Make changes on any machine through a pull request as usual.

```bash
dotfiles-sync install    # once per machine (setup.sh does it on macOS)
dotfiles-sync status     # the last result
dotfiles-sync            # sync now
```

Most configs are symlinks into this repo, so pulling applies them; the agent
instructions are rebuilt after each pull. It never overwrites local work: it
skips and says why when the clone is on another branch, has its own commits on
`main`, or has local edits the update would touch. A new shell prints a warning
while the last sync has a problem. Encrypted files in `private/` are never
restored automatically, since a machine may keep its own version: the status
says when they changed, and `private-configs status` shows the difference.

### Agent instructions

Claude Code, Codex, Antigravity and Pi get the same global instructions on
every machine, built by `agent-instructions` from the encrypted
`private/agents.md.sops`, Pi's own `agents/pi.md` and the machine's
`~/.config/agents/local.md` (not in the repo). `dotfiles-sync` rebuilds them
after each pull.

```bash
agent-instructions show > /tmp/agents.md   # edit it, then:
agent-instructions save /tmp/agents.md     # encrypt, rebuild; commit through a PR
```

### Guides for agents

`~/guides/` holds guides every agent reads (the writing tone guide, and any
others). They are stored as one encrypted file, `private/guides.tar.gz.sops`,
so even their names stay private.

```bash
guides status   # what differs from the saved copy
guides save     # after editing a guide; then commit through a pull request
guides restore  # dotfiles-sync does this when a pull brings new guides
```

### Private Configs

This repo is public, so configs with host names, work paths or tokens are
stored only encrypted (same age key) in `private/*.sops`. They are copied, not
linked: the file in `$HOME` stays the one tools use.

```bash
private-configs status   # which live files changed since the last save
private-configs save     # encrypt changed files into private/
private-configs restore  # new machine: decrypt into $HOME (setup.sh runs this)
```

The list of files is at the top of `bin/private-configs`. Keep a copy of
`~/.config/sops/age/keys.txt` in 1Password: without it these can't be decrypted.

`private/xonix/` holds the encrypted runbook and config copies for my remote dev
server; its [README](private/xonix/README.md) says what is inside and how to read
it.

---

## Troubleshooting

```bash
# Check startup time
time zsh -i -c exit

# Verify tools
command -v tmux fzf zoxide eza wt

# Test session picker
tmux-session --help

# Test worktree dashboard
wt --help
```

---

## Requirements

- macOS 12+
- Ghostty or cmux (recommended) or any terminal
- Homebrew

---

## License

MIT
