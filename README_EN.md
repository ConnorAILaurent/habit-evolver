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
  <a href="README.md">中文文档</a> · <b>English</b> · <a href="presets/QUICKSTART_FINANCE.md">Finance &amp; Real-Estate Guide</a> · <a href="skill/references/automation-prompt.md">Daily Automation</a>
</p>

---

## Overview

**Habit-Evolver** is a **zero-dependency, 100% local, cross-agent self-evolving Skill** that remembers your formatting rules, structural preferences, domain conventions, tone, and deliverable standards across every new chat.

Once installed locally, it adapts to **your own real workflow** — whether you write financial reports, real-estate analyses, primary-market deal memos, academic papers, PRDs, or slide decks — without ever sending private documents or transcripts to external cloud memory services.

Compatible with **Antigravity, OpenAI Codex, Claude Code, Cursor, Gemini CLI, and Windsurf**.

---

## Why Habit-Evolver?

<p align="center">
  <img src="assets/loop-diagram.svg" alt="Habit-Evolver Closed-Loop Architecture" width="100%" />
</p>

- **Adaptive Local Domain Taxonomy**: Bootstraps in `auto` mode by scanning recent local sessions read-only to unlock relevant domain buckets (`finance-primary-market`, `academic-research`, `product-engineering`, `general`), and supports unlimited custom professions via `add-domain`.
- **Pre-Task BM25 Recall (`recall`)**: Mixed Chinese/English BM25 retrieval loads only the habits relevant to the current task — preventing prompt bloat while keeping hard rules front and center.
- **Pre-Delivery Self-Check (`checklist`)**: Converts confirmed preferences and past pitfalls into an actionable verification checklist the agent runs *before* handing you the deliverable.
- **Anti-Bloat Merging & 2-Strike Promotion (`add`)**: Automatically merges near-duplicate requirements within the same domain and promotes any correction repeated **≥ 2 times** into a high-priority **`hard` rule**.
- **Daily Local Sleep Mining (`mine-daily` + `install-schedule`)**: Schedules daily read-only local transcript mining via macOS `launchd` (catches up after sleep/wake) or Linux `cron`, redacts PII/secrets automatically, stages a readable Markdown digest, and backs up every update for one-command `rollback`.

---

## Quick Start

### Option 1: Let Your AI Agent Install It

Clone or download a release zip from [Releases](https://github.com/ConnorAILaurent/habit-evolver/releases), pass the folder to Antigravity / Codex / Claude Code, and say:

> *"Run `./install.sh --preset auto --with-rule --schedule 23:30` inside this folder to install Habit-Evolver, and set up daily habit reflection following `skill/references/automation-prompt.md`."*

### Option 2: Terminal One-Liner (macOS / Linux)

```bash
git clone https://github.com/ConnorAILaurent/habit-evolver.git
cd habit-evolver

# Adaptive auto-detect install + Antigravity always-on rule + daily 23:30 local mining
./install.sh --preset auto --with-rule --schedule 23:30

# Or pick a domain preset directly:
#   finance-primary-market | academic-research | product-engineering | general
./install.sh --preset finance-primary-market --with-rule --schedule 23:30
```

---

## Privacy & Safety Guarantees

- **Zero External Network Calls**: Pure Python 3.10+ standard library; everything stays inside `~/.habit-evolver/`.
- **Automatic PII & Credential Redaction**: Strips API keys (`sk-`, `AIza`, `ghp_`, `xox*`), Bearer/JWT tokens, private key headers, phone numbers, bank card numbers, national IDs, and emails before staging.
- **Stage-then-Adopt + Snapshot Rollback**: Daily mined candidates write to `~/.habit-evolver/staging/daily_digest_YYYY-MM-DD.md` without silently overwriting manual rules; every write creates a backup in `backups/` restorable via `rollback`.
- **Safe Uninstall**: `./uninstall.sh` removes skills and schedules while preserving `~/.habit-evolver/` by default (pass `--purge-data` only if you want to wipe local habits).

---

## CLI Cheat Sheet & Tests

```bash
CLI="$HOME/.agents/skills/habit-evolver/scripts/habit_evolver.py"

python3 "$CLI" status
python3 "$CLI" add --domain financial_report --title "Use billions with 2 decimals" --rule "Standardize all table currency amounts to billions with 2 decimal places." --priority hard
python3 "$CLI" recall --query "primary market real estate investment memo"
python3 "$CLI" checklist --task "Q4 commercial real estate memo"
python3 "$CLI" mine-daily --lookback-hours 24
python3 "$CLI" adopt --file ~/.habit-evolver/staging/candidates_YYYY-MM-DD.json --all
python3 "$CLI" rollback

# Run automated test suite
python3 -m unittest discover -s tests -v
```

## License

[MIT](LICENSE)
