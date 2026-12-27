#!/usr/bin/env python3
"""Automated unittest suite for Habit-Evolver v1.2 (pure Python 3.10+ stdlib)."""

from __future__ import annotations

import http.server
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import threading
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

            mdir2 = tmp / "mem_fin"
            res_fin = he.init_or_bootstrap(mdir2, preset="finance-primary-market")
            self.assertEqual(res_fin["preset"], "business-finance")
            self.assertIn("primary_market", res_fin["domains"])

            dom = he.add_custom_domain(mdir, "design_review", "设计评审规范", ["留白", "动效", "figma"])
            self.assertEqual(dom["domain"], "design_review")

    def test_daily_mining_redaction_assistant_filter_adopt_and_rollback(self) -> None:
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
                    "text": "以后所有汇报 PPT 必须每页底部加一句核心结论，不要再堆砌大段文字，联系 13812345678 或 user@company.com，密钥 sk-1234567890abcdefghij。\nassistant: 这句引用助手的话必须被过滤掉避免误入。",
                },
                {
                    "role": "user",
                    "text": "之前说过一次了，以后汇报 PPT 必须每页底部加一句核心结论，别堆大段文字，卡号 6222021234567890123，联系 13812345678。",
                },
                {"type": "PLANNER_RESPONSE", "source": "MODEL", "content": "以后必须避免这种模型自言自语被提取。"},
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

    def test_cross_platform_schedule_dry_runs_and_skill_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            mdir = pathlib.Path(td)
            mac_res = he.install_schedule(mdir, hour=23, minute=15, dry_run=True, target_platform="macos")
            self.assertEqual(mac_res["platform"], "macos-launchd")
            self.assertIn("StartCalendarInterval", mac_res["plist"])

            lin_res = he.install_schedule(mdir, hour=23, minute=15, dry_run=True, target_platform="linux")
            self.assertEqual(lin_res["platform"], "cron")
            self.assertIn("15 23 * * *", lin_res["cron_line"])

            win_res = he.install_schedule(mdir, hour=23, minute=15, dry_run=True, target_platform="windows")
            self.assertEqual(win_res["platform"], "windows-schtasks")
            self.assertEqual(win_res["task_name"], "HabitEvolverDaily")
            self.assertIn("23:15", win_res["command"])
            self.assertIn("mine-daily", win_res["command_str"])

        skill_md = (REPO_ROOT / "skill/SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill_md.startswith("---\n"))
        self.assertIn("name: habit-evolver", skill_md)
        self.assertTrue((REPO_ROOT / "skill/references/automation-prompt.md").exists())
        self.assertTrue((REPO_ROOT / "install.ps1").exists())
        self.assertTrue((REPO_ROOT / "uninstall.ps1").exists())

    def test_cross_client_native_hooks_install_preserve_and_uninstall(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            fake_home = pathlib.Path(td)
            (fake_home / ".claude").mkdir()
            (fake_home / ".cursor").mkdir()
            (fake_home / ".codex").mkdir()

            # Pre-seed existing Claude settings & Codex AGENTS.md to verify non-destructive merge
            claude_settings = fake_home / ".claude/settings.json"
            claude_settings.write_text(json.dumps({
                "theme": "dark",
                "hooks": {"UserPromptSubmit": [{"matcher": "*.py", "hooks": [{"type": "command", "command": "echo existing"}]}]},
            }), encoding="utf-8")
            codex_agents = fake_home / ".codex/AGENTS.md"
            codex_agents.write_text("# My Existing Codex Rules\nKeep tests green.\n", encoding="utf-8")

            res = he.install_native_hooks(clients=["auto"], rules_dir=REPO_ROOT / "rules", home_dir=fake_home)
            self.assertEqual(res["status"], "OK")
            self.assertTrue((fake_home / ".gemini/config/rules/habit-evolver.md").exists())
            self.assertTrue((fake_home / ".cursor/rules/habit-evolver.mdc").exists())

            # Verify Claude Code merge kept existing theme + existing hook + added Habit-Evolver hook idempotently
            merged_claude = json.loads(claude_settings.read_text(encoding="utf-8"))
            self.assertEqual(merged_claude["theme"], "dark")
            ups = merged_claude["hooks"]["UserPromptSubmit"]
            self.assertEqual(len(ups), 2)
            # Re-install must stay idempotent (still 2 hooks, no duplicate)
            he.install_native_hooks(clients=["auto"], rules_dir=REPO_ROOT / "rules", home_dir=fake_home)
            self.assertEqual(len(json.loads(claude_settings.read_text(encoding="utf-8"))["hooks"]["UserPromptSubmit"]), 2)

            # Verify Codex AGENTS.md kept existing lines and wrapped Habit-Evolver block in markers
            agents_txt = codex_agents.read_text(encoding="utf-8")
            self.assertIn("Keep tests green.", agents_txt)
            self.assertIn(he.CODEX_BLOCK_START, agents_txt)

            # Clean uninstall must remove ONLY Habit-Evolver hooks/blocks and preserve user's own config
            un = he.uninstall_native_hooks(home_dir=fake_home)
            self.assertEqual(un["status"], "OK")
            self.assertFalse((fake_home / ".cursor/rules/habit-evolver.mdc").exists())
            after_claude = json.loads(claude_settings.read_text(encoding="utf-8"))
            self.assertEqual(after_claude["theme"], "dark")
            self.assertEqual(len(after_claude["hooks"]["UserPromptSubmit"]), 1)
            after_agents = codex_agents.read_text(encoding="utf-8")
            self.assertIn("Keep tests green.", after_agents)
            self.assertNotIn(he.CODEX_BLOCK_START, after_agents)

    def test_claude_hook_subprocess_injection_and_fail_open(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            mdir = pathlib.Path(td)
            he.init_or_bootstrap(mdir, preset="general")
            he.add_or_reinforce_habit(
                mdir,
                domain="slides_and_visuals",
                title="PPT 页底必须有单行结论栏",
                rule="每页数据页底部必须配醒目单行结论栏。",
                priority="hard",
                tags=["ppt", "汇报"],
            )
            hook_script = SCRIPTS_DIR / "claude_hook.py"
            env = dict(os.environ, HABIT_EVOLVER_DIR=str(mdir))

            # Actionable prompt -> injects additionalContext JSON
            p1 = subprocess.run(
                [sys.executable, str(hook_script)],
                input=json.dumps({"prompt": "帮我制作一份季度项目汇报 PPT"}),
                capture_output=True, text=True, env=env, encoding="utf-8",
            )
            self.assertEqual(p1.returncode, 0)
            out1 = json.loads(p1.stdout)
            self.assertEqual(out1["hookSpecificOutput"]["hookEventName"], "UserPromptSubmit")
            self.assertIn("PPT 页底必须有单行结论栏", out1["hookSpecificOutput"]["additionalContext"])

            # Trivial greeting -> silent exit 0
            p2 = subprocess.run(
                [sys.executable, str(hook_script)],
                input=json.dumps({"prompt": "你好"}),
                capture_output=True, text=True, env=env, encoding="utf-8",
            )
            self.assertEqual(p2.returncode, 0)
            self.assertEqual(p2.stdout.strip(), "")

            # Malformed stdin -> fail-open exit 0
            p3 = subprocess.run(
                [sys.executable, str(hook_script)],
                input="not-valid-json{{{",
                capture_output=True, text=True, env=env, encoding="utf-8",
            )
            self.assertEqual(p3.returncode, 0)

    def test_semantic_mine_export_firewall_and_local_ollama_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            mdir = tmp / "mem"
            he.init_or_bootstrap(mdir, preset="general")
            logs = tmp / "sessions"
            logs.mkdir()
            (logs / "transcript.jsonl").write_text(
                json.dumps({
                    "role": "user",
                    "text": "这版海报文字框太单调了，我希望带真实界面模拟和矢量示意图，信息饱满别留大片空白，邮箱 test@example.com。",
                }, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )

            # 1. Export-prompt-only works offline with full PII redaction
            exp = he.semantic_mine_candidates(mdir, lookback_hours=24, extra_roots=[logs], export_prompt_only=True)
            self.assertEqual(exp["status"], "PROMPT_EXPORTED")
            prompt_txt = pathlib.Path(exp["prompt_file"]).read_text(encoding="utf-8")
            self.assertNotIn("test@example.com", prompt_txt)
            self.assertIn("[REDACTED:EMAIL]", prompt_txt)

            # 2. Non-localhost endpoint blocked unless --allow-remote is passed
            blk = he.semantic_mine_candidates(
                mdir, lookback_hours=24, extra_roots=[logs],
                base_url="https://api.example.com/v1", allow_remote=False,
            )
            self.assertEqual(blk["status"], "REMOTE_BLOCKED")

            # 3. Mocked local Ollama server roundtrip + adopt
            class _FakeOllama(http.server.BaseHTTPRequestHandler):
                def do_POST(self) -> None:  # noqa: N802
                    length = int(self.headers.get("Content-Length", "0"))
                    body = json.loads(self.rfile.read(length).decode("utf-8"))
                    # Verify PII was already redacted BEFORE request left client
                    joined = json.dumps(body, ensure_ascii=False)
                    assert "test@example.com" not in joined
                    reply = {
                        "choices": [{
                            "message": {
                                "content": json.dumps({
                                    "habits": [{
                                        "domain": "slides_and_visuals",
                                        "title": "海报拒绝单薄纯文字框，须配模拟窗与矢量图",
                                        "rule": "宣传海报须配备真实界面模拟与矢量示意图，保持页面饱满且层次清晰。",
                                        "check_rule": "逐张检查海报视觉饱满度与图示清晰度。",
                                        "anti_pattern": "切忌做成单调纯文字框并留下大片空白。",
                                        "priority": "preference",
                                        "evidence_count": 2,
                                    }]
                                }, ensure_ascii=False)
                            }
                        }]
                    }
                    raw = json.dumps(reply, ensure_ascii=False).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)

                def log_message(self, format: str, *args: object) -> None:  # noqa: A002
                    return

            server = http.server.HTTPServer(("127.0.0.1", 0), _FakeOllama)
            port = server.server_address[1]
            t = threading.Thread(target=server.serve_forever, daemon=True)
            t.start()
            try:
                sem = he.semantic_mine_candidates(
                    mdir, lookback_hours=24, extra_roots=[logs],
                    base_url=f"http://127.0.0.1:{port}/v1", model="qwen2.5:7b",
                )
                self.assertEqual(sem["status"], "OK")
                self.assertEqual(sem["candidates_count"], 1)
                self.assertEqual(sem["candidates"][0]["suggested_priority"], "hard")  # evidence_count=2
                ad = he.adopt_candidates(mdir, pathlib.Path(sem["candidates_file"]), adopt_all=True)
                self.assertEqual(ad["adopted"], 1)
                habits = he.load_store(mdir)["habits"]
                self.assertEqual(habits[0]["check_rule"], "逐张检查海报视觉饱满度与图示清晰度。")
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
