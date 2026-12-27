#!/usr/bin/env bash
set -euo pipefail

# Habit-Evolver safe uninstaller.
# By default, preserves ~/.habit-evolver/ user data unless --purge-data is passed.

PURGE_DATA=0
MEMORY_DIR="${HABIT_EVOLVER_DIR:-$HOME/.habit-evolver}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --purge-data) PURGE_DATA=1; shift ;;
    --memory-dir) MEMORY_DIR="${2:?Missing --memory-dir value}"; shift 2 ;;
    -h|--help)
      echo "Usage: ./uninstall.sh [--purge-data] [--memory-dir DIR]"
      exit 0
      ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

CANONICAL_DIR="$HOME/.agents/skills/habit-evolver"
if [[ -f "$CANONICAL_DIR/scripts/habit_evolver.py" ]]; then
  python3 "$CANONICAL_DIR/scripts/habit_evolver.py" uninstall-schedule >/dev/null 2>&1 || true
  python3 "$CANONICAL_DIR/scripts/habit_evolver.py" uninstall-hooks >/dev/null 2>&1 || true
fi

for p in \
  "$HOME/.gemini/config/skills/habit-evolver" \
  "$HOME/.gemini/skills/habit-evolver" \
  "$HOME/.claude/skills/habit-evolver" \
  "$HOME/.cursor/skills/habit-evolver" \
  "$HOME/.codeium/windsurf/skills/habit-evolver" \
  "$HOME/.gemini/config/rules/habit-evolver.md" \
  "$HOME/.cursor/rules/habit-evolver.mdc" \
  "$CANONICAL_DIR"
do
  if [[ -L "$p" || -e "$p" ]]; then
    rm -rf "$p"
    echo "[OK] Removed $p"
  fi
done

if [[ "$PURGE_DATA" -eq 1 ]]; then
  rm -rf "$MEMORY_DIR"
  echo "[OK] Purged local memory directory: $MEMORY_DIR"
else
  echo "[KEEP] Your personal habit memory was preserved at: $MEMORY_DIR"
fi
