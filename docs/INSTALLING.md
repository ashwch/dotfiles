# Installing things

One way to install each kind of thing, the same on every machine. Check first
that it isn't already there: `command -v TOOL`.

| What | How | Write it down in |
| --- | --- | --- |
| Command-line tool or Mac app | `brew install` | [`Brewfile`](../Brewfile) |
| Python tool that isn't in Homebrew | `uv tool install` | the list below |
| Node tool that isn't in Homebrew | `pnpm add -g` | the list below |
| Rust tool that isn't in Homebrew | `cargo install --locked` | the list below |
| Python version | `uv python install` | nothing |
| Node version | `pnpm runtime set node <version> -g` | nothing |
| Linux system library or service | `apt` | the server's rebuild scripts |
| Something a project needs | the project's own package manager and lockfile | the project |
| A tool version a repo pins in `.tool-versions` | `asdf install` in that repo | nothing |
| One-time use | `uvx`, `pnpm dlx` or `bunx` | nothing |

Don't use `npm install -g`, `pip install` outside a virtual environment,
`go install`, `curl … | sh` or a hand-downloaded binary. If nothing in the table
works, ask first and add the exception below.

## Exceptions

| Tool | Mac | Linux | Why |
| --- | --- | --- | --- |
| Claude Code, Antigravity, Rex | own installer | own installer | They update themselves |
| dev-center | its app | its release download | Same version on both |
| Codex | Homebrew | `pnpm add -g @openai/codex` | Works; not worth moving |
| pnpm | own installer | own installer | It installs Node, so it can't depend on it |
| Rust | `rustup` from Homebrew | rustup.rs installer | Never the Homebrew `rust` formula: it hides rustup's toolchains |
| uv | Homebrew | own installer | The dev-center service only looks in `~/.local/bin` |
| Terraform 1.5.7 | Homebrew | HashiCorp download, signature checked | Homebrew on Linux doesn't have it |
| gh, 1Password CLI, Chrome, Tailscale | Homebrew or the app | the vendor's `apt` repository | They ship system packages |

## Tools outside Homebrew

- **uv:** `poetry`, `pre-commit`, `pyright`, `ruff` (Mac), `pebble-tool` (xonix)
- **pnpm:** `@earendil-works/pi-coding-agent` (both), `vercel` (Mac)
- **cargo:** `tauri-cli`, `wasm-bindgen-cli` (Mac)

## Add a tool

1. Install it as the table says.
2. Add it to the `Brewfile` or the list above, on a branch, and open a pull
   request. Put it under "Every machine" unless it can only work on one system.
3. After the merge, run `brew bundle --file ~/dotfiles/Brewfile` on the other
   machine. Syncing updates the list but installs nothing.

To see what a machine is missing: `brew bundle check --verbose --file ~/dotfiles/Brewfile`.
