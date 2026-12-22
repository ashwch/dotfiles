#!/bin/bash

# Complete macOS Development Environment Setup
# Run this script on a fresh macOS system

set -e
set -o pipefail

echo "🍎 Setting up macOS Development Environment"
echo "==========================================="

# Check if we're on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "❌ This script is designed for macOS only"
    exit 1
fi

# Install Command Line Tools if not present
if ! xcode-select -p &> /dev/null; then
    echo "📦 Installing Command Line Tools..."
    xcode-select --install
    echo "⏳ Please complete the Command Line Tools installation and re-run this script"
    exit 0
fi

# Install Homebrew if not present
if ! command -v brew &> /dev/null; then
    echo "🍺 Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
    eval "$(/opt/homebrew/bin/brew shellenv)"
fi

echo "📦 Installing essential tools via Homebrew..."

# Core tools required by .zshrc
brew install \
    git \
    starship \
    zsh-syntax-highlighting \
    zsh-autosuggestions

# Modern CLI replacements
brew install \
    eza \
    zoxide \
    fzf \
    ripgrep \
    fd \
    bat \
    jq \
    yq

# Development tools
brew install gh

# Optional but useful tools
brew install \
    thefuck \
    btop \
    httpie \
    tmux \
    tree \
    ashwch/tap/wt

# Install fonts for better terminal experience
echo "🔤 Installing Nerd Fonts..."
brew install --cask font-fira-code-nerd-font

# Setup FZF key bindings
echo "🔍 Setting up FZF..."
$(brew --prefix)/opt/fzf/install --key-bindings --completion --no-update-rc

# uv manages Python versions, environments and tools
echo "🐍 Installing uv..."
brew install uv

# Install standalone pnpm and use it to manage Node.js.
#
# First-principles model:
#   standalone pnpm -> pnpm runtime -> Node.js
#
# We intentionally do not install Homebrew node/pnpm/nvm here:
#   - Homebrew pnpm is a Node script, so it needs Node before it can run.
#   - nvm is an interactive shell function, so scripts and agents can miss it.
#   - standalone pnpm can bootstrap itself, then install Node with `pnpm runtime`.
echo "🟠 Setting up pnpm-managed Node.js..."
PNPM_VERSION="${PNPM_VERSION:-11.1.3}"
export PNPM_HOME="${PNPM_HOME:-$HOME/.local/share/pnpm}"
export PATH="$PNPM_HOME/bin:$PATH"

# The pnpm installer appends a generated `# pnpm ... # pnpm end` PATH block to
# a shell startup file. On this repo, ~/.zshrc is often a symlink to
# ~/dotfiles/.zshrc, so leaving that generated block would mutate the tracked
# dotfile during setup. PATH ownership belongs in .zshenv instead.
remove_pnpm_shell_block() {
    local file="$1"
    [ -f "$file" ] || return 0
    perl -0pi -e 's/\n?^# pnpm\nexport PNPM_HOME=.*?\n# pnpm end\n?/\n/msg' "$file"
}

if [ ! -x "$PNPM_HOME/bin/pnpm" ] || [ "$("$PNPM_HOME/bin/pnpm" -v 2>/dev/null || true)" != "$PNPM_VERSION" ]; then
    curl -fsSL https://get.pnpm.io/install.sh | env PNPM_VERSION="$PNPM_VERSION" PNPM_HOME="$PNPM_HOME" SHELL="/bin/zsh" sh -
fi

# setup.sh symlinks ~/.zshenv for PATH; avoid committing/duplicating pnpm's generated shell block.
remove_pnpm_shell_block "$HOME/.zshrc"
remove_pnpm_shell_block "$HOME/.zprofile"
remove_pnpm_shell_block "$HOME/.profile"
remove_pnpm_shell_block "$HOME/.bashrc"

export PATH="$PNPM_HOME/bin:$PATH"
pnpm runtime set node lts -g

# Some projects swap in pnpm 10, which needs this for `pnpm add -g` to work.
mkdir -p "$HOME/.config/pnpm"
grep -qs '^global-bin-dir=' "$HOME/.config/pnpm/rc" || echo "global-bin-dir=$PNPM_HOME/bin" >> "$HOME/.config/pnpm/rc"

# Print the exact binaries that a fresh shell should find. This makes PATH bugs
# obvious during setup instead of later inside an editor, script, or agent.
echo "   pnpm: $(command -v pnpm)"
echo "   node: $(command -v node)"

echo "✅ All tools installed successfully!"
echo ""
echo "🔗 Setting up dotfiles..."

# Create backup directory
BACKUP_DIR="$HOME/dotfiles_backup_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"
echo "📁 Created backup directory: $BACKUP_DIR"

# Function to backup and symlink files
backup_and_link() {
    local source="$1"
    local target="$2"
    
    if [ -f "$target" ] || [ -L "$target" ]; then
        echo "📋 Backing up existing $target"
        cp "$target" "$BACKUP_DIR/"
    fi
    
    echo "🔗 Linking $source -> $target"
    ln -sf "$source" "$target"
}

# Install main configuration files
DOTFILES_DIR="$HOME/dotfiles"
backup_and_link "$DOTFILES_DIR/.zshrc"      "$HOME/.zshrc"
backup_and_link "$DOTFILES_DIR/.zshenv"     "$HOME/.zshenv"
backup_and_link "$DOTFILES_DIR/.gitconfig"  "$HOME/.gitconfig"
backup_and_link "$DOTFILES_DIR/.fzf.zsh"    "$HOME/.fzf.zsh"
backup_and_link "$DOTFILES_DIR/.editorconfig" "$HOME/.editorconfig"
backup_and_link "$DOTFILES_DIR/.inputrc"    "$HOME/.inputrc"
backup_and_link "$DOTFILES_DIR/.tmux.conf"  "$HOME/.tmux.conf"

# Install config directory files
mkdir -p "$HOME/.config/git"
backup_and_link "$DOTFILES_DIR/.config/starship.toml" "$HOME/.config/starship.toml"
backup_and_link "$DOTFILES_DIR/.config/git/ignore" "$HOME/.config/git/ignore"

# Install Ghostty config
echo "👻 Setting up Ghostty config..."
mkdir -p "$HOME/.config/ghostty"
mkdir -p "$HOME/Library/Application Support/com.mitchellh.ghostty"

if [ -f "$DOTFILES_DIR/.config/ghostty/config" ]; then
    # Link to standard XDG location
    backup_and_link "$DOTFILES_DIR/.config/ghostty/config" "$HOME/.config/ghostty/config"
    
    # Also link to Ghostty's default macOS location
    GHOSTTY_DEFAULT="$HOME/Library/Application Support/com.mitchellh.ghostty/config"
    if [ -f "$GHOSTTY_DEFAULT" ] || [ -L "$GHOSTTY_DEFAULT" ]; then
        echo "📋 Backing up existing Ghostty default config"
        cp "$GHOSTTY_DEFAULT" "$BACKUP_DIR/" 2>/dev/null || true
    fi
    backup_and_link "$DOTFILES_DIR/.config/ghostty/config" "$GHOSTTY_DEFAULT"
    
    echo "✅ Ghostty configuration linked to both locations"
else
    echo "⚠️  No Ghostty config found - skipping"
fi

# Install Zed config
echo "🧩 Setting up Zed config..."
mkdir -p "$HOME/.config/zed"
mkdir -p "$HOME/Library/Application Support/Zed"

if [ -f "$DOTFILES_DIR/.config/zed/settings.json" ]; then
    backup_and_link "$DOTFILES_DIR/.config/zed/settings.json" "$HOME/.config/zed/settings.json"
else
    echo "⚠️  No Zed settings.json found - skipping"
fi

if [ -f "$DOTFILES_DIR/.config/zed/keymap.json" ]; then
    backup_and_link "$DOTFILES_DIR/.config/zed/keymap.json" "$HOME/.config/zed/keymap.json"
else
    echo "⚠️  No Zed keymap.json found - skipping"
fi

if [ -d "$DOTFILES_DIR/.config/zed/extensions" ]; then
    echo "🧩 Installing Zed extensions snapshot..."
    mkdir -p "$HOME/Library/Application Support/Zed/extensions"

    # Back up existing extensions (directory copy; best-effort)
    if [ -d "$HOME/Library/Application Support/Zed/extensions" ] && [ ! -L "$HOME/Library/Application Support/Zed/extensions" ]; then
        cp -R "$HOME/Library/Application Support/Zed/extensions" "$BACKUP_DIR/" 2>/dev/null || true
    fi

    rsync -a "$DOTFILES_DIR/.config/zed/extensions/" "$HOME/Library/Application Support/Zed/extensions/" 2>/dev/null || \
        cp -R "$DOTFILES_DIR/.config/zed/extensions/." "$HOME/Library/Application Support/Zed/extensions/"
else
    echo "ℹ️  No Zed extensions snapshot found - skipping"
fi

# Install Claude Code settings
echo "🤖 Setting up Claude Code settings..."
mkdir -p "$HOME/.claude"

if [ -f "$DOTFILES_DIR/.claude/settings.json" ]; then
    backup_and_link "$DOTFILES_DIR/.claude/settings.json" "$HOME/.claude/settings.json"
    echo "✅ Claude Code main settings configured"
fi

if [ -f "$DOTFILES_DIR/.claude/settings.local.json" ]; then
    backup_and_link "$DOTFILES_DIR/.claude/settings.local.json" "$HOME/.claude/settings.local.json"
    echo "✅ Claude Code local settings configured"
fi

if [ ! -f "$DOTFILES_DIR/.claude/settings.json" ] && [ ! -f "$DOTFILES_DIR/.claude/settings.local.json" ]; then
    echo "⚠️  No Claude settings found - skipping"
fi

# Install tool configs that live at the same path under $HOME as in this repo.
# Each is linked only if the repo has it; the parent folder is created first.
echo "🔧 Setting up tool configs..."
link_tool_config() {
    local relative_path="$1"
    [ -f "$DOTFILES_DIR/$relative_path" ] || return 0
    mkdir -p "$(dirname "$HOME/$relative_path")"
    backup_and_link "$DOTFILES_DIR/$relative_path" "$HOME/$relative_path"
}
link_tool_config ".config/rex/init.lua"     # Rex terminal: keys + agent resume rules
link_tool_config ".config/gh/config.yml"    # GitHub CLI settings (auth stays in hosts.yml)
link_tool_config ".config/btop/btop.conf"   # btop
link_tool_config ".gemini/settings.json"    # Gemini CLI settings

# Global instructions for Claude, Codex, Antigravity and Pi, built from the
# encrypted private/agents.md.sops, agents/pi.md and this machine's own
# ~/.config/agents/local.md. Needs the age key.
echo "🤖 Writing agent instructions..."
"$DOTFILES_DIR/bin/agent-instructions" || echo "ℹ️  Agent instructions skipped (no age key yet); run agent-instructions once it is in place."

# Pull and apply main every 10 minutes, so changes merged from any machine
# reach this one.
echo "🔄 Installing dotfiles-sync..."
"$DOTFILES_DIR/bin/dotfiles-sync" install

# Private configs (ssh, npm token, Codex, work shell) are stored encrypted in
# private/ and copied into place, never linked: this repo is public.
if [ -f "$HOME/.config/sops/age/keys.txt" ]; then
    echo "🔐 Restoring private configs..."
    "$DOTFILES_DIR/bin/private-configs" restore
    "$DOTFILES_DIR/bin/guides" restore
else
    echo "ℹ️  No age key at ~/.config/sops/age/keys.txt - skipping private configs."
    echo "   Copy the key from 1Password, then run: private-configs restore"
fi

# Install custom scripts
echo "🛠️ Setting up custom scripts..."
if [ -d "$DOTFILES_DIR/bin" ]; then
    # Make sure all scripts in bin/ are executable
    chmod +x "$DOTFILES_DIR/bin/"*
    echo "✅ Custom scripts made executable"
else
    echo "⚠️  No bin directory found - creating empty one"
    mkdir -p "$DOTFILES_DIR/bin"
fi

# Install TPM (Tmux Plugin Manager) and plugins
echo "🔌 Setting up tmux plugins..."
TPM_DIR="$HOME/.tmux/plugins/tpm"
if [ ! -d "$TPM_DIR" ]; then
    echo "📥 Installing TPM..."
    git clone https://github.com/tmux-plugins/tpm "$TPM_DIR"
else
    echo "📦 TPM already installed, updating..."
    git -C "$TPM_DIR" pull
fi

# Install tmux plugins
if command -v tmux &> /dev/null; then
    echo "📥 Installing tmux plugins..."
    # Clone plugins directly (more reliable than TPM script outside tmux)
    PLUGIN_DIR="$HOME/.tmux/plugins"

    for plugin in "laktak/extrakto" "fcsonline/tmux-thumbs" "wfxr/tmux-fzf-url"; do
        plugin_name=$(basename "$plugin")
        if [ ! -d "$PLUGIN_DIR/$plugin_name" ]; then
            echo "  Installing $plugin_name..."
            git clone "https://github.com/$plugin" "$PLUGIN_DIR/$plugin_name"
        else
            echo "  $plugin_name already installed"
        fi
    done

    # Build tmux-thumbs (requires Rust, will skip if not available)
    if [ -d "$PLUGIN_DIR/tmux-thumbs" ] && command -v cargo &> /dev/null; then
        echo "  Building tmux-thumbs..."
        (cd "$PLUGIN_DIR/tmux-thumbs" && cargo build --release 2>/dev/null) || echo "  Skipping thumbs build (Rust not available)"
    fi

    echo "✅ tmux plugins installed"
else
    echo "⚠️  tmux not found, skipping plugin installation"
    echo "   Run 'Ctrl-a I' inside tmux to install plugins later"
fi

# Install packages from Brewfile
if [ -f "$DOTFILES_DIR/Brewfile" ]; then
    echo "📦 Installing packages from Brewfile..."
    brew bundle --file="$DOTFILES_DIR/Brewfile"
fi

echo "✅ Dotfiles installed successfully!"

echo ""
echo "📝 Final configuration steps:"
echo "1. Restart your terminal or run: exec zsh -l"
echo "2. Node.js is managed by pnpm runtime: pnpm runtime set node lts -g"
echo "   Docs: ~/dotfiles/docs/NODE_TOOLCHAIN.md"
echo "3. Configure Git with your details:"
echo "   git config --global user.name \"Your Name\""
echo "   git config --global user.email \"your.email@example.com\""
echo ""
echo "📦 tmux plugins installed:"
echo "   - extrakto (Ctrl-a Tab for fzf copy)"
echo "   - thumbs (Ctrl-a Space for hint copy)"
echo "   - fzf-url (Ctrl-a u to open URLs)"
echo ""
echo "🎉 Your development environment is ready!"
