# Command-line tools and Mac apps, for every machine: brew bundle --file ~/dotfiles/Brewfile
# How to choose where a tool comes from: docs/INSTALLING.md
# Edit this file by hand. Never run "brew bundle dump": it would drop the Linux part and these notes.

# --- Every machine ---

tap "ashwch/tap", trusted: true
tap "diversioteam/tap", "https://github.com/DiversioTeam/homebrew-tap", trusted: true
tap "oven-sh/bun", trusted: true

# Shell and files
brew "bat"
brew "btop"
brew "eza"
brew "fastmod"
brew "fd"
brew "fzf"
brew "httpie"
brew "hyperfine"
brew "jq"
brew "ncdu"
brew "pv"
brew "ripgrep"
brew "starship"
brew "tmux"
brew "tree"
brew "watch"
brew "yq"
brew "zoxide"
brew "zsh-autosuggestions"
brew "zsh-syntax-highlighting"
brew "ashwch/tap/auto-uv-env"
brew "ashwch/tap/wt"

# Development
brew "asdf"                  # only for repos that pin tools in .tool-versions
brew "ast-grep"
brew "go"
brew "go-task"
brew "just"
brew "pinact"
brew "shellcheck"
brew "zizmor"
brew "oven-sh/bun/bun"

# Cloud and secrets
brew "age"
brew "awscli"
brew "cloudflared"
brew "gnupg"
brew "sops"
brew "terragrunt"

# Work
brew "diversioteam/tap/courage-session", trusted: true
brew "diversioteam/tap/local-ci", pin: true, trusted: true
brew "diversioteam/tap/rex-agents", trusted: true
brew "diversioteam/tap/rextop", trusted: true
brew "diversioteam/tap/site-lens", trusted: true

# --- Linux only ---

if OS.linux?
  brew "git-delta"
  brew "llama.cpp"
end

# --- Mac only ---

if OS.mac?
  tap "agavra/tap"
  tap "arthur-ficial/tap", "https://github.com/Arthur-Ficial/homebrew-tap"
  tap "cosineai/tap", "https://github.com/CosineAI/homebrew-tap"
  tap "manaflow-ai/cmux"
  tap "steipete/tap", trusted: { casks: ["codexbar"] }

  # From apt or their own installers on Linux
  brew "gh"
  brew "rustup"
  brew "tailscale"
  brew "terraform"
  brew "uv"
  cask "1password-cli"
  cask "codex"

  # Command line
  brew "agavra/tap/tuicr", trusted: true
  brew "bash"
  brew "coreutils"
  brew "logrotate"
  brew "mkcert"
  brew "nmap"
  brew "p7zip"
  brew "pandoc"
  brew "poppler"
  brew "rsync"               # macOS ships a limited openrsync
  brew "tldr"
  brew "undercutf1"
  brew "wp-cli"

  # Languages and libraries
  brew "cairo"
  brew "cocoapods"
  brew "glib"
  brew "gobject-introspection"
  brew "llvm"
  brew "openjdk@21"
  brew "pango"
  brew "php"
  brew "pkgconf"
  brew "wasm-pack"

  # Cloud
  brew "aws-vault"
  brew "circleci"
  brew "tflint"
  cask "azure-cli"
  cask "gcloud-cli"
  cask "ngrok"
  cask "session-manager-plugin"

  # Databases
  brew "pgbouncer"
  brew "postgresql@17", restart_service: :changed
  brew "redis", restart_service: :changed

  # Media and AI
  brew "agg"
  brew "asciinema"
  brew "espeak-ng"
  brew "hugo"
  brew "sox"
  brew "whisper.cpp"
  cask "rawtherapee"

  # Apps
  cask "cmux"
  cask "font-fira-code-nerd-font"
  cask "ghostty"
  cask "hiddenbar"
  cask "kiro-cli"
  cask "maccy"
  cask "stats"
  cask "tomatobar"
  cask "zed"

  # Android
  cask "android-commandlinetools"
  cask "android-platform-tools"
end
