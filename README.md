# dotfiles

My development setup for a Mac and an always-on Linux server: the same shell,
the same keys and the same coding agents on both, kept in step automatically.

```mermaid
flowchart LR
    PR["Pull request<br/>from any machine"] --> main["main"]
    main -->|every 10 minutes| mac["Mac"]
    main -->|every 10 minutes| linux["Linux server"]
    mac & linux --> live["Shell, terminals, git<br/>and agent instructions"]
```

## What's in here

| | |
| --- | --- |
| **Shell** | zsh with no framework, Starship prompt, `eza`, `zoxide`, `ripgrep`, `fd`, `bat`, `fzf` |
| **Terminals** | [Rex](.config/rex/init.lua), [Ghostty](.config/ghostty/config) (cmux reads the same file) and [tmux](.tmux.conf). [Keyboard shortcuts](docs/TERMINALS.md) |
| **Coding agents** | One set of instructions and guides for Claude Code, Codex, Antigravity and Pi |
| **Languages** | Python through `uv`, Node.js through [standalone pnpm](docs/NODE_TOOLCHAIN.md) |
| **Editor** | [Zed](.config/zed/settings.json) settings, keys and extensions |
| **Private files** | Work settings, guides and server notes, readable only with my key. [How it works](docs/SYNC_AND_PRIVATE_FILES.md) |

## Set up a machine

First put the age key from 1Password at `~/.config/sops/age/keys.txt`. Without
it everything still installs, except the private files and agent instructions.

### Mac

```bash
git clone https://github.com/ashwch/dotfiles ~/dotfiles
~/dotfiles/setup.sh
```

It installs everything in the [Brewfile](Brewfile), copies the
files it replaces to `~/dotfiles_backup_<date>`, links the configs and turns on
syncing. It is safe to run again.

### Linux

`setup.sh` is for macOS only. On Linux, install zsh, git and
[Homebrew](https://brew.sh), then link the shared configs:

```bash
git clone https://github.com/ashwch/dotfiles ~/dotfiles && cd ~/dotfiles
for f in .zshrc .zshenv .zsh .gitconfig .fzf.zsh .inputrc .editorconfig .tmux.conf \
         .config/starship.toml .config/git/ignore .config/rex/init.lua \
         .config/gh/config.yml .config/btop/btop.conf; do
  mkdir -p ~/"$(dirname "$f")"
  if [ -e ~/"$f" ] && [ ! -L ~/"$f" ]; then mv ~/"$f" ~/"$f.before-dotfiles"; fi
  ln -sfn ~/dotfiles/"$f" ~/"$f"
done
sudo ln -s /home/linuxbrew/.linuxbrew /opt/homebrew   # the configs use the Mac's path
/opt/homebrew/bin/brew bundle --file Brewfile
export PATH="/opt/homebrew/bin:$PATH"
bin/guides restore && bin/agent-instructions
bin/dotfiles-sync install
```

To rebuild my own server, start from [its encrypted runbook](private/xonix/README.md).

## Everyday commands

| Command | What it does |
| --- | --- |
| `dotfiles-sync status` | Did the last sync work? |
| `dotfiles-sync` | Sync now |
| `agent-usage` | How much of each coding agent's plan is left |
| `agent-instructions show` | Print the shared agent instructions |
| `mcp-remote-quiet login URL` | Sign in to a remote MCP server once, for agents that connect through `mcp-remote-quiet URL`. They never open a sign-in page themselves |
| `guides status` | Which agent guides changed since the last save |
| `private-configs status` | Which private configs changed since the last save |
| `secrets edit` | Edit the encrypted environment secrets |
| `tmux-session` | Pick or start a tmux session |
| `wt` | Browse git worktrees |

## Work on a server from a Mac

[`remote-server/`](remote-server/README.md) has small scripts that send files from a
server to your Mac and share the clipboard between them. They work on their own,
without the rest of this repository.

## Install something

Each kind of tool has one way in, the same on every machine: usually `brew install`
and a line in the [Brewfile](Brewfile). [Which way for what](docs/INSTALLING.md).

## Change something

1. Edit on a branch and open a pull request. Most configs are links into this
   repo, so an edit is live on that machine straight away.
2. Merge it. Every other machine has it within 10 minutes.

Settings for one machine only go in `~/.zshrc.local`, which is never synced and
loads last, so it wins.

## Where things are

```text
.zshrc  .zshenv       shell
.config/              rex, ghostty, zed, starship, git, gh, btop
bin/                  the commands above
agents/  .claude/     agent settings that can be public
private/              encrypted files (*.sops)
docs/                 the details
Brewfile              tools for both machines
setup.sh              Mac install
```

## If you're not me

Take whatever is useful, but copy the parts you want instead of running
`setup.sh`: it links my git identity and agent settings and installs all my apps.

[MIT](LICENSE)
