#!/usr/bin/env python3
"""Automated unittest suite for Habit-Evolver (pure Python 3.10+ stdlib)."""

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
    def test_auto_bootstrap_detects_finance_and_custom_domain(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            mdir = tmp / "mem"
            logs = tmp / "sessions"
            logs.mkdir()
            (logs / "transcript.jsonl").write_text(
                json.dumps({"role": "user", "text": "帮我改一份金融一级市场项目尽调和房产租金回报率估值报告"}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            res = he.init_or_bootstrap(mdir, preset="auto", extra_roots=[logs])
            self.assertIn("finance-primary-market", res["detected_presets"])
            self.assertIn("primary_market", res["domains"])
            self.assertIn("real_estate", res["domains"])

            # Dynamic custom domain creation
            dom = he.add_custom_domain(mdir, "legal_contracts", "法律合同审阅", ["违约金", "赔偿", "条款"])
            self.assertEqual(dom["domain"], "legal_contracts")

    def test_add_reinforce_2strike_promotion_recall_and_checklist(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            mdir = pathlib.Path(td)
            he.init_or_bootstrap(mdir, preset="finance-primary-market")

            r1 = he.add_or_reinforce_habit(
                mdir,
                domain="financial_report",
                title="金融报告表格金额统一用亿元并保留两位小数",
                rule="所有金融报告与房产分析表格中的金额统一换算为亿元，保留两位小数并注明口径。",
                check_rule="逐表检查金额单位是否为亿元且统一保留两位小数。",
                anti_pattern="同一张表里混用万元和亿元，或小数位数不统一。",
                priority="preference",
                tags=["亿元", "小数位", "表格"],
            )
            self.assertEqual(r1["action"], "created")
            self.assertEqual(r1["habit"]["priority"], "preference")

            # Reinforcing near-duplicate merges and promotes to hard rule
            r2 = he.add_or_reinforce_habit(
                mdir,
                domain="financial_report",
                title="金融报告表格金额统一用亿元保留两位小数",
                rule="所有金融报告表格金额统一用亿元并保留两位小数，表头注明口径与时间范围。",
                priority="preference",
            )
            self.assertEqual(r2["action"], "reinforced")
            self.assertEqual(r2["habit"]["repeat_count"], 2)
            self.assertEqual(r2["habit"]["priority"], "hard")

            he.add_or_reinforce_habit(
                mdir,
                domain="primary_market",
                title="一级市场尽调报告首页必须结论先行",
                rule="一级市场项目尽调与投决报告开篇先给投资结论、估值区间和Top-3核心风险。",
                priority="hard",
                tags=["一级市场", "尽调", "结论先行"],
            )

            rec = he.recall_habits(mdir, "写一份商业地产一级市场项目尽调与估值报告", top_k=5)
            ids = [h["id"] for h in rec["habits"]]
            self.assertIn("HB-002", ids)

            chk = he.build_checklist(mdir, "一级市场项目尽调报告", domains=["primary_market", "financial_report"])
            self.assertEqual(chk["count"], 2)
            self.assertIn("【必检硬规矩】", chk["markdown"])
            self.assertTrue((mdir / "work_habits.md").exists())

    def test_daily_mining_dynamic_unlock_redaction_adopt_and_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            mdir = tmp / "mem"
            # Start with bare general preset to prove adaptive unlocking during daily mining
            he.init_or_bootstrap(mdir, preset="general")

            log_dir = tmp / "sessions"
            log_dir.mkdir()
            transcript = log_dir / "transcript.jsonl"
            records = [
                {
                    "role": "user",
                    "text": "以后所有房产分析报告必须先写核心区位供需和租金回报率，不要再一上来堆宏观套话，联系 13812345678 或 alice@fund.com，密钥 sk-1234567890abcdefghij。",
                },
                {
                    "role": "user",
                    "text": "之前说过一次了，以后房产分析报告必须先写核心区位供需和租金回报率，别堆宏观套话，卡号 6222021234567890123，联系 13812345678。",
                },
                {"role": "assistant", "text": "收到。"},
                {"role": "user", "text": "今天天气真不错"},
            ]
            transcript.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n", encoding="utf-8")

            mined = he.mine_daily_candidates(mdir, lookback_hours=24, extra_roots=[log_dir])
            self.assertEqual(mined["sessions_scanned"], 1)
            self.assertIn("real_estate", mined["newly_unlocked_domains"])
            self.assertEqual(mined["candidates_count"], 1)
            cand = mined["candidates"][0]
            self.assertEqual(cand["domain"], "real_estate")
            self.assertEqual(cand["occurrences"], 2)
            self.assertEqual(cand["suggested_priority"], "hard")
            for secret in ("13812345678", "alice@fund.com", "6222021234567890123", "sk-1234567890abcdefghij"):
                self.assertNotIn(secret, cand["rule"])
            self.assertIn("[REDACTED:PHONE]", cand["rule"])
            self.assertIn("[REDACTED:API_KEY]", cand["rule"])

            ad = he.adopt_candidates(mdir, pathlib.Path(mined["candidates_file"]), adopt_all=True)
            self.assertEqual(ad["adopted"], 1)
            self.assertEqual(len(he.load_store(mdir)["habits"]), 1)

            # Re-mining produces 0 duplicates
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
