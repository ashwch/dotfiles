#!/bin/bash
# Claude Code PostToolUse hook for ruff linting (diagnostic-only).
#
# Intentionally passes `--no-fix` and never runs `ruff format`: mutating Python
# files on disk underneath an active agent invalidates its file-read cache
# ("File has been modified since read") and causes edit retries.

set -u

LOG_DIR="${RUFF_HOOK_LOG_DIR:-$HOME/.local/share/claude-alert}"
LOG_FILE="$LOG_DIR/ruff-hook.log"
MAX_LOG_BYTES="${RUFF_HOOK_MAX_LOG_BYTES:-1048576}" # 1 MiB

mkdir -p "$LOG_DIR" 2>/dev/null || true

rotate_log_if_needed() {
    if [[ -f "$LOG_FILE" ]]; then
        local size
        size=$(wc -c < "$LOG_FILE" 2>/dev/null | tr -d ' ' || echo 0)
        if [[ "${size:-0}" -gt "$MAX_LOG_BYTES" ]]; then
            mv -f "$LOG_FILE" "$LOG_FILE.1" 2>/dev/null || true
        fi
    fi
}

log_line() {
    rotate_log_if_needed
    printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" >> "$LOG_FILE" 2>/dev/null || true
}

INPUT=$(cat)

if ! command -v jq >/dev/null 2>&1; then
    exit 0
fi

if ! TOOL_NAME=$(printf '%s' "$INPUT" | jq -er '.tool_name // ""' 2>/dev/null); then
    log_line "skip invalid-json"
    exit 0
fi

case "$TOOL_NAME" in
    Write|Edit|MultiEdit) ;;
    *) exit 0 ;;
esac

if ! FILE_PATH=$(printf '%s' "$INPUT" | jq -er '.tool_input.file_path // ""' 2>/dev/null); then
    exit 0
fi

# Fast exit for non-Python files or missing paths.
if [[ -z "$FILE_PATH" || "$FILE_PATH" != *.py || ! -f "$FILE_PATH" ]]; then
    exit 0
fi

# Resolve to an absolute path so relative paths never loop at `dirname . == "."`.
FILE_DIR=$(cd "$(dirname -- "$FILE_PATH")" 2>/dev/null && pwd -P) || exit 0
ABS_FILE="$FILE_DIR/$(basename -- "$FILE_PATH")"

PROJECT_DIR="$FILE_DIR"
while [[ "$PROJECT_DIR" != "/" && ! -f "$PROJECT_DIR/pyproject.toml" ]]; do
    PARENT=$(dirname -- "$PROJECT_DIR")
    [[ "$PARENT" == "$PROJECT_DIR" ]] && break
    PROJECT_DIR="$PARENT"
done

if [[ ! -f "$PROJECT_DIR/pyproject.toml" ]]; then
    exit 0
fi

# Prefer trusted global ruff (or uv) rather than executing an untrusted repo's .venv binary.
RUFF_CMD=()
if command -v ruff >/dev/null 2>&1; then
    RUFF_CMD=("$(command -v ruff)")
elif command -v uv >/dev/null 2>&1; then
    RUFF_CMD=(uv run --no-sync ruff)
else
    exit 0
fi

RUFF_OUTPUT=$(cd "$PROJECT_DIR" && "${RUFF_CMD[@]}" check --no-fix --output-format concise -- "$ABS_FILE" 2>&1)
RUFF_EXIT=$?

if [[ $RUFF_EXIT -ne 0 ]]; then
    FIRST_LINE=$(printf '%s\n' "$RUFF_OUTPUT" | head -n 1)
    log_line "warn exit=$RUFF_EXIT file=$ABS_FILE detail=$FIRST_LINE"
else
    log_line "ok file=$ABS_FILE"
fi

exit 0
