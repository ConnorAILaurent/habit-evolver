#!/usr/bin/env bash
set -euo pipefail

# Habit-Evolver one-command cross-agent local installer (macOS / Linux)
# Zero sudo required. Zero third-party Python dependencies.
# Usage:
#   ./install.sh [--preset auto|general|academic-research|business-finance|product-engineering|legal-consulting|content-teaching]
#                [--with-rule] [--with-hooks] [--clients auto|all|antigravity,cursor,claude,codex]
#                [--schedule HH:MM] [--memory-dir DIR]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PRESET="auto"
WITH_RULE=0
WITH_HOOKS=0
CLIENTS="auto"
SCHEDULE=""
MEMORY_DIR="${HABIT_EVOLVER_DIR:-$HOME/.habit-evolver}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --preset) PRESET="${2:?Missing --preset value}"; shift 2 ;;
    --with-rule) WITH_RULE=1; shift ;;
    --with-hooks) WITH_HOOKS=1; shift ;;
    --clients) CLIENTS="${2:?Missing --clients value}"; shift 2 ;;
    --schedule) SCHEDULE="${2:?Missing --schedule HH:MM}"; shift 2 ;;
    --memory-dir) MEMORY_DIR="${2:?Missing --memory-dir value}"; shift 2 ;;
    -h|--help)
      echo "Usage: ./install.sh [--preset auto|general|academic-research|business-finance|product-engineering|legal-consulting|content-teaching] [--with-rule] [--with-hooks] [--clients auto|all|antigravity,cursor,claude,codex] [--schedule HH:MM] [--memory-dir DIR]"
      exit 0
      ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

command -v python3 >/dev/null 2>&1 || { echo "Error: python3 (>= 3.10) is required." >&2; exit 1; }

# 1. Install canonical skill copy into ~/.agents/skills/habit-evolver
CANONICAL_DIR="$HOME/.agents/skills/habit-evolver"
mkdir -p "$HOME/.agents/skills"
rm -rf "$CANONICAL_DIR"
cp -R "$SCRIPT_DIR/skill" "$CANONICAL_DIR"
chmod +x "$CANONICAL_DIR/scripts/habit_evolver.py" "$CANONICAL_DIR/scripts/claude_hook.py"
echo "[OK] Installed canonical skill -> $CANONICAL_DIR"

# 2. Symlink into detected AI coding/office agent skill directories
LINK_TARGETS=(
  "$HOME/.gemini/config/skills"
  "$HOME/.gemini/skills"
  "$HOME/.claude/skills"
  "$HOME/.cursor/skills"
  "$HOME/.codeium/windsurf/skills"
)

for target_root in "${LINK_TARGETS[@]}"; do
  parent_dir="$(dirname "$target_root")"
  if [[ -d "$parent_dir" || "$target_root" == "$HOME/.gemini/config/skills" ]]; then
    mkdir -p "$target_root"
    link_path="$target_root/habit-evolver"
    rm -rf "$link_path"
    ln -s "$CANONICAL_DIR" "$link_path"
    echo "[OK] Linked skill -> $link_path"
  fi
done

CLI="$CANONICAL_DIR/scripts/habit_evolver.py"

# 3. Install Antigravity always-on rule & optional cross-client native hooks (Cursor .mdc, Claude Code hook, Codex AGENTS.md)
if [[ "$WITH_HOOKS" -eq 1 ]]; then
  IFS=',' read -r -a CLIENT_ARR <<< "$CLIENTS"
  python3 "$CLI" --memory-dir "$MEMORY_DIR" install-hooks --clients "${CLIENT_ARR[@]}" --rules-dir "$SCRIPT_DIR/rules"
elif [[ "$WITH_RULE" -eq 1 ]]; then
  python3 "$CLI" --memory-dir "$MEMORY_DIR" install-hooks --clients antigravity --rules-dir "$SCRIPT_DIR/rules"
fi

# 4. Initialize adaptive local memory store
python3 "$CLI" --memory-dir "$MEMORY_DIR" init --preset "$PRESET"

# 5. Optional: install daily local mining schedule
if [[ -n "$SCHEDULE" ]]; then
  HOUR="${SCHEDULE%%:*}"
  MINUTE="${SCHEDULE##*:}"
  python3 "$CLI" --memory-dir "$MEMORY_DIR" install-schedule --hour "$((10#$HOUR))" --minute "$((10#$MINUTE))"
fi

echo ""
echo "Habit-Evolver installation complete!"
echo "  Local memory file : $MEMORY_DIR/work_habits.md"
echo "  Skill location    : $CANONICAL_DIR/SKILL.md"
echo "  Check status      : python3 \"$CLI\" status"
