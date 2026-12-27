#!/usr/bin/env python3
"""Automated unittest suite for Habit-Evolver v1.1 (pure Python 3.10+ stdlib)."""

from __future__ import annotations

import json
import pathlib
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skill/scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import habit_evolver as he  # noqa: E402


class TestHabitEvolver(unittest.TestCase):
    def test_universal_core_domains_and_2strike_promotion(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            mdir = pathlib.Path(td)
            init_res = he.init_or_bootstrap(mdir, preset="general")
            for core_key in (
                "documents_and_reports",
                "slides_and_visuals",
                "spreadsheets_and_data",
                "video_and_media",
                "product_and_web",
                "code_and_engineering",
                "tone_and_taboos",
                "workflow_and_files",
                "general",
            ):
                self.assertIn(core_key, init_res["domains"])

            r1 = he.add_or_reinforce_habit(
                mdir,
                domain="slides_and_visuals",
                title="汇报 PPT 每页底部必须给出一句核心结论",
                rule="制作汇报 PPT 时，每一页数据或方案页底部必须配单行醒目结论栏。",
                check_rule="逐页核查是否存在单行核心结论栏。",
                anti_pattern="整页堆砌长段文字没有核心观点。",
                priority="preference",
                tags=["ppt", "汇报", "结论"],
            )
            self.assertEqual(r1["action"], "created")
            self.assertEqual(r1["habit"]["priority"], "preference")

            r2 = he.add_or_reinforce_habit(
                mdir,
                domain="slides_and_visuals",
                title="汇报 PPT 每页底部必须配一句核心结论",
                rule="制作汇报 PPT 时，每页底部必须给出单行醒目结论栏并避免密集大段文字。",
                priority="preference",
            )
            self.assertEqual(r2["action"], "reinforced")
            self.assertEqual(r2["habit"]["repeat_count"], 2)
            self.assertEqual(r2["habit"]["priority"], "hard")

            he.add_or_reinforce_habit(
                mdir,
                domain="spreadsheets_and_data",
                title="表格数字统一单位并保留两位小数",
                rule="Excel 和 Markdown 表格中的数值统一单位并固定保留两位小数，表头注明口径。",
                priority="hard",
                tags=["表格", "小数位", "单位"],
            )

            rec = he.recall_habits(mdir, "整理一份季度汇报 PPT 和汇总表格", top_k=5)
            ids = [h["id"] for h in rec["habits"]]
            self.assertIn("HB-001", ids)
            self.assertIn("HB-002", ids)

            chk = he.build_checklist(mdir, "季度汇报 PPT 与数据表格", domains=["slides_and_visuals", "spreadsheets_and_data"])
            self.assertEqual(chk["count"], 2)
            self.assertIn("【必检硬规矩】", chk["markdown"])

            # Verify new `guide` command steers LLM with Hard Rules + Anti-Patterns + Self-Check
            gd = he.build_guidance_block(mdir, "季度汇报 PPT 与数据表格", domains=["slides_and_visuals", "spreadsheets_and_data"])
            self.assertEqual(gd["hard_count"], 2)
            self.assertIn("必守硬规矩", gd["markdown"])
            self.assertIn("历史踩坑禁区", gd["markdown"])
            self.assertTrue((mdir / "work_habits.md").exists())

    def test_auto_bootstrap_presets_aliases_and_custom_domain(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            mdir = tmp / "mem"
            logs = tmp / "sessions"
            logs.mkdir()
            (logs / "transcript.jsonl").write_text(
                json.dumps({"role": "user", "text": "帮我审查这份法务合同违约条款和免责协议，同时整理 SCI 论文消融实验"}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            res = he.init_or_bootstrap(mdir, preset="auto", extra_roots=[logs])
            self.assertIn("legal-consulting", res["detected_presets"])
            self.assertIn("academic-research", res["detected_presets"])
            self.assertIn("legal_contracts", res["domains"])
            self.assertIn("academic_paper", res["domains"])

            # Backward-compatible alias finance-primary-market -> business-finance
            mdir2 = tmp / "mem_fin"
            res_fin = he.init_or_bootstrap(mdir2, preset="finance-primary-market")
            self.assertEqual(res_fin["preset"], "business-finance")
            self.assertIn("primary_market", res_fin["domains"])

            # Dynamic custom domain creation
            dom = he.add_custom_domain(mdir, "design_review", "设计评审规范", ["留白", "动效", "figma"])
            self.assertEqual(dom["domain"], "design_review")

    def test_daily_mining_dynamic_unlock_redaction_adopt_and_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            mdir = tmp / "mem"
            he.init_or_bootstrap(mdir, preset="general")

            log_dir = tmp / "sessions"
            log_dir.mkdir()
            transcript = log_dir / "transcript.jsonl"
            records = [
                {
                    "role": "user",
                    "text": "以后所有汇报 PPT 必须每页底部加一句核心结论，不要再堆砌大段文字，联系 13812345678 或 user@company.com，密钥 sk-1234567890abcdefghij。",
                },
                {
                    "role": "user",
                    "text": "之前说过一次了，以后汇报 PPT 必须每页底部加一句核心结论，别堆大段文字，卡号 6222021234567890123，联系 13812345678。",
                },
                {"role": "assistant", "text": "收到。"},
                {"role": "user", "text": "今天天气真不错"},
            ]
            transcript.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n", encoding="utf-8")

            mined = he.mine_daily_candidates(mdir, lookback_hours=24, extra_roots=[log_dir])
            self.assertEqual(mined["sessions_scanned"], 1)
            self.assertEqual(mined["candidates_count"], 1)
            cand = mined["candidates"][0]
            self.assertEqual(cand["domain"], "slides_and_visuals")
            self.assertEqual(cand["occurrences"], 2)
            self.assertEqual(cand["suggested_priority"], "hard")
            for secret in ("13812345678", "user@company.com", "6222021234567890123", "sk-1234567890abcdefghij"):
                self.assertNotIn(secret, cand["rule"])
            self.assertIn("[REDACTED:PHONE]", cand["rule"])
            self.assertIn("[REDACTED:API_KEY]", cand["rule"])

            ad = he.adopt_candidates(mdir, pathlib.Path(mined["candidates_file"]), adopt_all=True)
            self.assertEqual(ad["adopted"], 1)
            self.assertEqual(len(he.load_store(mdir)["habits"]), 1)

            mined2 = he.mine_daily_candidates(mdir, lookback_hours=24, extra_roots=[log_dir])
            self.assertEqual(mined2["candidates_count"], 0)

            rb = he.rollback_latest(mdir)
            self.assertEqual(rb["status"], "ROLLED_BACK")
            self.assertEqual(len(he.load_store(mdir)["habits"]), 0)

    def test_schedule_dry_run_and_skill_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            res = he.install_schedule(pathlib.Path(td), hour=23, minute=15, dry_run=True)
            self.assertEqual(res["status"], "DRY_RUN")
            self.assertIn("mine-daily", res.get("plist", "") + res.get("cron_line", ""))

        skill_md = (REPO_ROOT / "skill/SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill_md.startswith("---\n"))
        self.assertIn("name: habit-evolver", skill_md)
        self.assertTrue((REPO_ROOT / "skill/references/automation-prompt.md").exists())


if __name__ == "__main__":
    unittest.main()
