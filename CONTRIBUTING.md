# Contributing to Habit-Evolver

Thank you for helping make AI agents remember human craft without cloud lock-in!

## Ways to Contribute

1. **Share a Domain Preset (`presets/<domain>.json`)**
   - Add domain partitions and bilingual keywords for your field (e.g., architecture, healthcare research, design systems, film editing, quantitative trading).
   - Presets must contain **only domain partitions and trigger keywords** — never personal rules, private workflows, or identifiable data.
2. **Improve Local Mining & Clustering (`skill/scripts/habit_evolver.py`)**
   - Keep **zero third-party Python dependencies** (Python 3.10+ standard library only).
   - Keep **100% local-first privacy** — no network calls, no telemetry, read-only log scanning.
3. **Add Client Adapters (`install.sh` / Windows PowerShell)**
   - Help support additional local AI coding and writing agents.

## Local Verification Checklist

Before opening a Pull Request, run:

```bash
python3 -m unittest discover -s tests -v
```

Please make sure all unit tests pass and no personal paths, emails, tokens, or private transcripts are committed.
