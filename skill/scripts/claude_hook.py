#!/usr/bin/env python3
"""Claude Code UserPromptSubmit hook for Habit-Evolver (zero dependencies, fail-open).

Reads Claude Code hook payload JSON from stdin, recalls relevant local habits from
~/.habit-evolver/ using habit_evolver.build_guidance_block(), and returns
additionalContext so Claude Code automatically follows your personal deliverable
standards on every fresh session.

Always exits 0 cleanly on any error or empty store so it never blocks prompts.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import sys

TRIVIAL_RE = re.compile(
    r"^\s*(hi|hello|hey|thanks|thank you|ok|okay|yes|no|好的|好|谢谢|你好|在吗|嗯|收到)[!！。.?？~～]*\s*$",
    re.I,
)


def main() -> int:
    try:
        for stream in (sys.stdin, sys.stdout):
            if hasattr(stream, "reconfigure"):
                try:
                    stream.reconfigure(encoding="utf-8", errors="replace")
                except Exception:
                    pass
        raw = sys.stdin.read()
        if not raw.strip():
            return 0
        payload = json.loads(raw)
        prompt = str(payload.get("prompt") or payload.get("user_prompt") or "").strip()
        if len(prompt) < 8 or TRIVIAL_RE.match(prompt):
            return 0

        memory_dir = pathlib.Path(os.environ.get("HABIT_EVOLVER_DIR", str(pathlib.Path.home() / ".habit-evolver"))).expanduser()
        if not (memory_dir / "habits_store.json").exists():
            return 0

        scripts_dir = pathlib.Path(__file__).resolve().parent
        if str(scripts_dir) not in sys.path:
            sys.path.insert(0, str(scripts_dir))
        import habit_evolver as he  # noqa: E402

        store = he.load_store(memory_dir)
        active = [h for h in store.get("habits", []) if not h.get("archived")]
        if not active:
            return 0

        guide = he.build_guidance_block(memory_dir, prompt, top_k=6)
        if guide.get("count", 0) <= 0:
            return 0

        out = {
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": (
                    "[Habit-Evolver Local Standards — Auto-Loaded Before Execution]\n"
                    + guide["markdown"]
                ),
            }
        }
        sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    except Exception:
        # Fail-open by design: never block user prompts in Claude Code.
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
