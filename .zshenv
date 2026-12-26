# =====================================================
# Global Zsh Environment (non-interactive too)
#
# This file is sourced by every zsh instance (login,
# interactive, and non-interactive). Keep it focused on
# pure environment setup and PATH configuration.
# =====================================================

# XDG Base Directory
export XDG_CONFIG_HOME="$HOME/.config"
export XDG_DATA_HOME="$HOME/.local/share"
export XDG_CACHE_HOME="$HOME/.cache"

# Language & Locale
export LANG=en_US.UTF-8
export LC_ALL=en_US.UTF-8

# Default Programs
export EDITOR="zed --wait"       # Preferred editor
export VISUAL="zed --wait"       # Preferred visual editor
export BROWSER="open"      # macOS default browser launcher

# pnpm-managed Node.js runtime and global package bin directory.
#
# Why this lives in .zshenv instead of .zshrc:
#   .zshenv -> every zsh process, including non-interactive scripts/agents
#   .zshrc  -> interactive terminals only
#
# Keeping PNPM_HOME here means tools launched by editors, hooks, or agents see
# the same Node/pnpm binaries as an interactive terminal.
export PNPM_HOME="$HOME/.local/share/pnpm"

# PATH configuration
# Use the zsh-specific path array to avoid duplicates and make ordering explicit.
# "typeset -U" keeps entries unique.
#
# Mental model:
#   command lookup checks PATH from top to bottom
#   PNPM_HOME/bin first -> pnpm-managed node/pnpm win over Homebrew/system copies
typeset -U path PATH        # Deduplicate PATH while preserving order
path=(
  $PNPM_HOME/bin
  /opt/homebrew/opt/rustup/bin   # Rust from rustup, ahead of any Homebrew rust
  /opt/homebrew/bin
  /opt/homebrew/sbin
  $HOME/.local/bin
  $HOME/dotfiles/bin
  /opt/homebrew/opt/postgresql@17/bin
  $path
)
export PATH

# Tool-specific PATH additions that should be available in
# all shells (interactive and non-interactive).
path+=(
  $HOME/.cargo/bin              # rustup on Linux, and cargo install
  $HOME/.lmstudio/bin           # LM Studio CLI
  $HOME/.antigravity/antigravity/bin  # Antigravity virtualenv
)

# Python / cryptography diagnostics in all zsh contexts
export PYTHONFAULTHANDLER=1             # Show Python fault tracebacks
export RQ_WORKER_CLASS=rq.SimpleWorker   # Default RQ worker class
export CRYPTOGRAPHY_OPENSSL_NO_LEGACY=1 # Disable legacy OpenSSL
# PYTHONTRACEMALLOC is not set here on purpose: it records every allocation and
# makes every Python process started from any zsh 3 to 10 times slower (a test
# run took 12:44 instead of 3:02). For one command: PYTHONTRACEMALLOC=1 python ...

# Library path fix needed for WeasyPrint when using UV's
# isolated Python environment.
export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib${DYLD_FALLBACK_LIBRARY_PATH:+:$DYLD_FALLBACK_LIBRARY_PATH}"

# Avoid zsh NOMATCH aborting non-interactive agent commands when a glob pattern
# (e.g. `rg --include=*.toml` or optional `*.env` checks) matches nothing.
if [[ ! -o interactive && -n "${CLAUDECODE:-}${CODEX_SANDBOX:-}${CODEX_CI:-}${ANTIGRAVITY_AGENT:-}${PI_CODING_AGENT_DIR:-}${REX_BLOCK:-}" ]]; then
  setopt nonomatch
fi
