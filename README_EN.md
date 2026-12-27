<p align="center">
  <img src="assets/banner.svg" alt="Habit-Evolver Banner" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/ConnorAILaurent/habit-evolver/actions/workflows/ci.yml"><img src="https://github.com/ConnorAILaurent/habit-evolver/actions/workflows/ci.yml/badge.svg" alt="CI Status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-10B981.svg" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B%20Stdlib%20Only-38BDF8.svg" alt="Python 3.10+ Stdlib">
  <img src="https://img.shields.io/badge/Dependencies-Zero-6366F1.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Privacy-100%25%20Local-F59E0B.svg" alt="100% Local">
</p>

<p align="center">
  <a href="README.md">中文文档</a> · <b>English</b> · <a href="https://connorailaurent.github.io/habit-evolver/">Interactive Showcase</a> · <a href="presets/README.md">Domain Presets</a> · <a href="skill/references/automation-prompt.md">Daily Automation</a>
</p>

---

## Overview

**Habit-Evolver** is a **universal, local-first, self-evolving Agent Skill** built for everyone who creates **documents, slide decks (PPT), spreadsheets, videos, products, web pages, code, emails, or any recurring deliverable** with AI agents.

Instead of repeating the same formatting, structural, visual, and stylistic corrections in every fresh chat, **Habit-Evolver** records your personalized habits and past pitfalls locally in `~/.habit-evolver/` and automatically generates a **structured Task Guidance Block (`guide`)** before every new task — steering the LLM autonomously to follow your standards and never repeat the same mistake twice.

- **Pure Python 3.10+ Standard Library** — zero external dependencies, zero `pip install` friction.
- **100% Local & Private** — zero cloud sync, automatic PII/credential redaction, backup & one-command rollback.
- **Cross-Agent Compatible** — works seamlessly with **Antigravity, OpenAI Codex, Claude Code, Cursor, Gemini CLI, and Windsurf**.

---

## Four-Step Self-Evolution Loop

<p align="center">
  <img src="assets/loop-diagram.svg" alt="Habit-Evolver Closed-Loop Architecture" width="100%" />
</p>

1. **Universal 9-Bucket Core + Adaptive Growth**: Ships with 9 universal deliverable buckets (`documents_and_reports`, `slides_and_visuals`, `spreadsheets_and_data`, `video_and_media`, `product_and_web`, `code_and_engineering`, `tone_and_taboos`, `workflow_and_files`, `general`). In `--preset auto` mode, it also unlocks vertical domain packs organically from your own work (`academic-research`, `business-finance`, `product-engineering`, `legal-consulting`, `content-teaching`), plus unlimited custom buckets via `add-domain`.
2. **Pre-Task Autonomous Guidance (`guide` & `recall`)**: Mixed Chinese/English BM25 retrieval assembles a crisp guidance block (`Hard Rules` + `Preferences` + `Past Pitfalls` + `Self-Check Items`) steering the LLM before it writes a single line.
3. **Pre-Delivery Self-Check (`checklist`)**: Generates a concrete deliverable checklist from your personal standards so the agent catches and fixes deviations *before* replying.
4. **Anti-Bloat Merging, 2-Strike Promotion & Daily Mining**: Near-duplicate corrections merge automatically; any requirement repeated **≥ 2 times** auto-promotes to a **`hard` rule**. Daily local mining (`mine-daily` + `install-schedule`) scans recent sessions read-only with PII redaction and writes a reviewable staging digest.

---

## Quick Start

### Option 1: Let Your AI Agent Install It

Clone or download the latest release from [Releases](https://github.com/ConnorAILaurent/habit-evolver/releases), pass the folder to Antigravity / Codex / Claude Code, and say:

> *"Run `./install.sh --preset auto --with-rule --schedule 23:30` inside this folder to install Habit-Evolver, and configure daily habit reflection using `skill/references/automation-prompt.md`."*

### Option 2: Terminal One-Liner (macOS / Linux)

```bash
git clone https://github.com/ConnorAILaurent/habit-evolver.git
cd habit-evolver

# Universal adaptive install + Antigravity always-on rule + nightly 23:30 local mining
./install.sh --preset auto --with-rule --schedule 23:30
```

---

## Universal CLI Cheat Sheet

```bash
CLI="$HOME/.agents/skills/habit-evolver/scripts/habit_evolver.py"

python3 "$CLI" status
python3 "$CLI" add --domain slides_and_visuals --title "One-line takeaway per slide" --rule "Every presentation slide must include a concise bottom takeaway bar." --priority hard
python3 "$CLI" add --domain documents_and_reports --title "Executive summary first" --rule "Start every formal report with a 1-page executive summary and key risks." --priority hard
python3 "$CLI" guide --task "quarterly report document, video script, and landing page"
python3 "$CLI" recall --query "quarterly report document and presentation slides"
python3 "$CLI" checklist --task "Q4 executive report and slide deck"
python3 "$CLI" mine-daily --lookback-hours 24
python3 "$CLI" adopt --file ~/.habit-evolver/staging/candidates_YYYY-MM-DD.json --all
python3 "$CLI" rollback

# Run automated test suite
python3 -m unittest discover -s tests -v
```

## License

[MIT](LICENSE)
