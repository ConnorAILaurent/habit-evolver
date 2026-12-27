#!/usr/bin/env python3
"""Habit-Evolver: Local Adaptive Self-Evolution Engine for AI Coding & Office Agents.

Zero external dependencies (Python 3.10+ standard library only).
100% local & privacy-safe: never transmits user transcripts, files, or habits
to any external server.

Core design:
1. Adaptive Domain Taxonomy: starts with clean universal core domains
   (`format_deliverable`, `structure_and_logic`, `tone_and_taboos`, `general`)
   plus optional industry presets (`finance-primary-market`, `academic-research`,
   `product-engineering`), and supports dynamically adding custom domains
   (`add-domain`) or auto-bootstrapping domain hints from local workspace names
   (`bootstrap`) so the skill adapts to ANY user's actual profession.
2. Mixed Chinese/English BM25 Retrieval (`recall`): loads only the habits
   relevant to the current task + matching hard rules (preventing context bloat).
3. Pre-Delivery Self-Check (`checklist`): generates a concrete verification
   checklist from active habits before handing deliverables to the user.
4. Anti-Bloat & 2-Strike Promotion (`add`): merges near-duplicate requirements
   within the same domain, increments `repeat_count`, and automatically promotes
   any requirement corrected >= 2 times to `priority="hard"`.
5. Local Multi-Agent Transcript Mining (`mine-daily`): read-only scans recent
   local Antigravity, Codex, and Claude Code JSONL transcripts, redacts PII &
   credentials (API keys, JWTs, phones, bank cards, ID cards, emails), clusters
   recurring correction signals, and writes a reviewable daily staging digest
   (`staging/daily_digest_YYYY-MM-DD.md`).
6. Safe Stage-then-Adopt (`adopt`) with automatic versioned snapshots (`backups/`)
   and one-command rollback (`rollback`).
7. Cross-Platform Daily Scheduling (`install-schedule` / `uninstall-schedule`):
   macOS LaunchAgent (`launchd`, runs missed jobs on wake) or Linux `crontab`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import pathlib
import platform
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from typing import Any


CORE_DOMAINS: dict[str, dict[str, Any]] = {
    "documents_and_reports": {
        "title": "文档与报告撰写（Documents & Reports）",
        "keywords": [
            "文档", "报告", "方案", "总结", "周报", "纪要", "word", "docx", "pdf", "markdown",
            "大纲", "结构", "结论先行", "摘要", "标题", "层级", "字体", "字号", "行距", "对齐",
            "页边距", "目录", "排版", "document", "report", "outline", "summary", "layout",
        ],
    },
    "slides_and_visuals": {
        "title": "PPT 汇报与图文视觉（Slides & Visuals）",
        "keywords": [
            "ppt", "pptx", "幻灯片", "演示", "汇报", "答辩", "slides", "deck", "图表", "配图",
            "海报", "封面", "配色", "版式", "布局", "卡片", "字重", "页数", "演讲备注", "chart", "figure",
        ],
    },
    "spreadsheets_and_data": {
        "title": "表格与数据交付（Spreadsheets & Data）",
        "keywords": [
            "表格", "excel", "xlsx", "csv", "数据", "口径", "单位", "亿元", "万元", "百分比",
            "小数", "保留", "公式", "汇总", "核对", "table", "spreadsheet", "metric", "decimal",
        ],
    },
    "video_and_media": {
        "title": "视频、动效与音频制作（Video & Media）",
        "keywords": [
            "视频", "剪辑", "动效", "动画", "分镜", "画幅", "比例", "9:20", "16:9", "字幕", "口播",
            "配音", "音效", "bgm", "转场", "片尾", "remotion", "mp4", "video", "motion", "audio",
        ],
    },
    "product_and_web": {
        "title": "产品、网页与交互体验（Product & Web）",
        "keywords": [
            "产品", "网页", "网站", "前端", "页面", "app", "小程序", "界面", "ui", "ux", "交互",
            "原型", "落地页", "prd", "响应式", "设计", "按钮", "导航", "web", "product", "frontend",
        ],
    },
    "code_and_engineering": {
        "title": "代码与工程规范（Code & Engineering）",
        "keywords": [
            "代码", "脚本", "编程", "重构", "测试", "接口", "api", "依赖", "注释", "目录",
            "复现", "日志", "git", "code", "test", "debug", "architecture",
        ],
    },
    "tone_and_taboos": {
        "title": "表达语气、用词与禁忌（Tone & Taboos）",
        "keywords": [
            "语气", "口吻", "官方", "啰嗦", "精简", "克制", "专业", "套话", "邮件",
            "破折号", "引号", "称呼", "落款", "翻译", "禁忌", "ai味", "tone", "concise", "style",
        ],
    },
    "workflow_and_files": {
        "title": "个人工作流与文件管理（Workflow & Files）",
        "keywords": [
            "流程", "步骤", "文件", "命名", "归类", "目录", "版本", "备份", "确认", "清单",
            "自检", "习惯", "提醒", "workflow", "checklist", "naming", "folder",
        ],
    },
    "general": {
        "title": "其他通用个人经验（General Experience）",
        "keywords": ["通用", "默认", "规则", "经验", "general", "habit"],
    },
}

BUILTIN_PRESETS: dict[str, dict[str, dict[str, Any]]] = {
    "general": {},
    "academic-research": {
        "academic_paper": {
            "title": "学术论文与审稿返修（Academic Papers & Peer Review）",
            "keywords": [
                "论文", "sci", "摘要", "引言", "实验", "消融", "引文", "参考文献",
                "审稿", "rebuttal", "latex", "manuscript", "ablation", "baseline",
            ],
        },
        "experiment_code": {
            "title": "科研代码与数据可复现（Research Code & Reproducibility）",
            "keywords": [
                "仿真", "算法", "训练", "随机种子", "原始数据", "复现", "日志",
                "benchmark", "seed", "reproducibility", "dataset",
            ],
        },
    },
    "business-finance": {
        "financial_report": {
            "title": "金融与行业研究（Financial & Industry Analysis）",
            "keywords": [
                "财报", "研报", "金融报告", "估值", "dcf", "pe", "pb", "ev/ebitda",
                "营收", "净利", "毛利", "现金流", "财务", "宏观", "债券", "利率", "投研", "行研",
            ],
        },
        "real_estate": {
            "title": "房产与不动产分析（Real Estate Analysis）",
            "keywords": [
                "房产", "地产", "不动产", "楼盘", "住宅", "商业地产", "写字楼",
                "租金", "回报率", "拿地", "土拍", "容积率", "去化", "房价", "物业", "reits", "cap rate",
            ],
        },
        "primary_market": {
            "title": "一级市场与并购尽调（Primary Market · PE/VC/M&A）",
            "keywords": [
                "一级市场", "募投管退", "尽调", "dd", "投决", "ic", "bp", "融资",
                "股权", "并购", "m&a", "估值逻辑", "对赌", "退出", "赛道", "标的", "创投", "私募", "pe/vc",
            ],
        },
    },
    "product-engineering": {
        "product_spec": {
            "title": "产品方案与需求文档（PRD & Product Strategy）",
            "keywords": ["prd", "需求", "用户画像", "竞品", "指标", "roadmap", "上线", "转化率"],
        },
        "software_engineering": {
            "title": "软件工程与代码规范（Software Engineering & QA）",
            "keywords": ["代码", "接口", "api", "测试", "重构", "性能", "前端", "后端", "架构", "bug"],
        },
    },
    "legal-consulting": {
        "legal_contracts": {
            "title": "法务合同与合规审阅（Legal & Compliance）",
            "keywords": ["合同", "条款", "违约", "免责", "法务", "合规", "审查", "协议", "legal", "clause"],
        },
        "consulting_advisory": {
            "title": "管理咨询与客户交付（Consulting & Client Delivery）",
            "keywords": ["咨询", "战略", "诊断", "客户汇报", "mece", "金字塔", "交付物", "consulting"],
        },
    },
    "content-teaching": {
        "content_creation": {
            "title": "内容创作与新媒体表达（Content & Media）",
            "keywords": ["公众号", "小红书", "脚本", "口播", "标题", "封面", "文案", "专栏", "运营"],
        },
        "teaching_materials": {
            "title": "教学讲义与课程材料（Teaching & Coursework）",
            "keywords": ["教案", "课件", "讲义", "试题", "作业", "课堂", "课程", "syllabus", "lecture"],
        },
    },
}

# Backward-compatible preset aliases
PRESET_ALIASES: dict[str, str] = {
    "finance-primary-market": "business-finance",
    "finance": "business-finance",
    "research": "academic-research",
    "engineering": "product-engineering",
    "legal": "legal-consulting",
    "content": "content-teaching",
}

TOKEN_RE = re.compile(r"[a-z0-9_]+|[\u4e00-\u9fff]", re.I)

CORRECTION_CUES = (
    re.compile(r"(以后|下次|每次|所有|一律|统一|必须|务必|记住|记下来|养成习惯)"),
    re.compile(r"(不要再|别再|千万别|严禁|避免|去掉|删掉|不要用|别写|别加)"),
    re.compile(r"(应该先|先给结论|先写结论|保留[一二两三四\d]位小数|单位用|口径要|格式不对|排版不对|语气太)"),
    re.compile(r"(之前说过|上次强调|又忘了|又做错|还是不对|重新改|再调一下)"),
    re.compile(r"\b(always|never|from now on|remember to|stop using|must include|format should|don't use)\b", re.I),
)

REDACT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("[REDACTED:API_KEY]", re.compile(r"\b(sk-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,}|ghp_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,})\b")),
    ("[REDACTED:TOKEN]", re.compile(r"\b(Bearer\s+[A-Za-z0-9._-]{20,}|eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,})\b")),
    ("[REDACTED:PRIVATE_KEY]", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("[REDACTED:PHONE]", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
    ("[REDACTED:BANK_CARD]", re.compile(r"(?<!\d)\d{16,19}(?!\d)")),
    ("[REDACTED:ID_NUMBER]", re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)")),
    ("[REDACTED:EMAIL]", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
)

LAUNCHD_LABEL = "io.github.habit-evolver.daily"
CRON_MARKER = "# habit-evolver-daily"
WIN_TASK_NAME = "HabitEvolverDaily"
CODEX_BLOCK_START = "<!-- habit-evolver:start -->"
CODEX_BLOCK_END = "<!-- habit-evolver:end -->"
CLAUDE_HOOK_MARKER = "claude_hook.py"
LOCALHOST_HOSTS = {"127.0.0.1", "localhost", "::1"}


def default_memory_dir() -> pathlib.Path:
    env_dir = os.environ.get("HABIT_EVOLVER_DIR")
    if env_dir:
        return pathlib.Path(env_dir).expanduser()
    return pathlib.Path.home() / ".habit-evolver"


def today_iso() -> str:
    return dt.date.today().isoformat()


def now_iso() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def tokenize(text: str) -> list[str]:
    raw = TOKEN_RE.findall(text.lower())
    tokens = list(raw)
    for i in range(len(raw) - 1):
        if "\u4e00" <= raw[i] <= "\u9fff" and "\u4e00" <= raw[i + 1] <= "\u9fff":
            tokens.append(raw[i] + raw[i + 1])
    return tokens


def redact_sensitive(text: str) -> str:
    cleaned = text
    for placeholder, pat in REDACT_PATTERNS:
        cleaned = pat.sub(placeholder, cleaned)
    return cleaned


def text_similarity(a: str, b: str) -> float:
    """Sørensen-Dice similarity over mixed ZH/EN tokens, ignoring redaction placeholders."""
    clean_a = re.sub(r"\[REDACTED:[A-Z_]+\]", "", a)
    clean_b = re.sub(r"\[REDACTED:[A-Z_]+\]", "", b)
    sa = set(tokenize(clean_a))
    sb = set(tokenize(clean_b))
    if not sa or not sb:
        return 0.0
    return (2.0 * len(sa & sb)) / (len(sa) + len(sb))


def _default_domains(preset: str = "general") -> dict[str, dict[str, Any]]:
    domains = {k: {"title": v["title"], "keywords": list(v["keywords"])} for k, v in CORE_DOMAINS.items()}
    extra = BUILTIN_PRESETS.get(preset, {})
    for k, v in extra.items():
        domains[k] = {"title": v["title"], "keywords": list(v["keywords"])}
    return domains


def load_store(memory_dir: pathlib.Path) -> dict[str, Any]:
    store_path = memory_dir / "habits_store.json"
    if store_path.exists():
        st = json.loads(store_path.read_text(encoding="utf-8"))
        # Backfill domains schema if loading an older file
        if "domains" not in st or not isinstance(st["domains"], dict):
            st["domains"] = _default_domains("general")
        return st
    return {
        "schema_version": 2,
        "profile_name": "Personal Work Habits & Deliverable Standards",
        "preset": "general",
        "updated_at": now_iso(),
        "version": 1,
        "domains": _default_domains("general"),
        "habits": [],
        "mined_hashes": [],
    }


def infer_domain(text: str, domains: dict[str, dict[str, Any]]) -> str:
    low = text.lower()
    best_domain = "general"
    best_hits = 0
    for dom_key, meta in domains.items():
        if dom_key == "general":
            continue
        kws = meta.get("keywords", [])
        hits = sum(1 for kw in kws if kw.lower() in low)
        if hits > best_hits:
            best_hits = hits
            best_domain = dom_key
    return best_domain


def backup_store(memory_dir: pathlib.Path, reason: str) -> pathlib.Path | None:
    store_path = memory_dir / "habits_store.json"
    if not store_path.exists():
        return None
    bdir = memory_dir / "backups"
    bdir.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    safe_reason = re.sub(r"[^a-zA-Z0-9_-]+", "_", reason)[:30]
    dst = bdir / f"habits_store_{ts}_{safe_reason}.json"
    shutil.copy2(store_path, dst)
    backups = sorted(bdir.glob("habits_store_*.json"))
    for old in backups[:-25]:
        old.unlink(missing_ok=True)
    return dst


def save_and_render(memory_dir: pathlib.Path, store: dict[str, Any]) -> None:
    memory_dir.mkdir(parents=True, exist_ok=True)
    store["updated_at"] = now_iso()
    (memory_dir / "habits_store.json").write_text(
        json.dumps(store, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    domains: dict[str, dict[str, Any]] = store.get("domains", _default_domains("general"))
    active_habits = [h for h in store.get("habits", []) if not h.get("archived")]

    lines = [
        f"# {store.get('profile_name', '个人工作习惯与成品偏好库')}",
        "",
        f"> **最后更新**：{store['updated_at']} ｜ **版本**：v{store.get('version', 1)} ｜ **当前预设**：`{store.get('preset', 'general')}`",
        "> **隐私说明**：本文件 100% 保存在你本机目录，可随时查阅或修改；Agent 每次开工前自动按工作场景召回，交稿前逐条自检。",
        "",
    ]

    # Put universal deliverable domains first, then dynamically unlocked/custom profession domains
    core_order = [
        "documents_and_reports",
        "slides_and_visuals",
        "spreadsheets_and_data",
        "video_and_media",
        "product_and_web",
        "code_and_engineering",
        "tone_and_taboos",
        "workflow_and_files",
        "general",
    ]
    custom_keys = [k for k in domains.keys() if k not in core_order]
    ordered_keys = [k for k in core_order if k in domains] + custom_keys

    for dom_key in ordered_keys:
        meta = domains[dom_key]
        lines.extend([f"## {meta.get('title', dom_key)} (`{dom_key}`)", ""])
        dom_items = [h for h in active_habits if h.get("domain") == dom_key]
        dom_items.sort(key=lambda x: (0 if x.get("priority") == "hard" else 1, -int(x.get("repeat_count", 1)), x.get("id", "")))
        if not dom_items:
            lines.append("- （暂无条目：在对话中提出要求并确认，或等待每日自动学习沉淀）")
        for h in dom_items:
            badge = "🔴 硬规矩" if h.get("priority") == "hard" else "🟡 偏好"
            src = "人工确认" if h.get("source") == "manual" else "每日学习采纳"
            rep = int(h.get("repeat_count", 1))
            chk = f"  \n  *交稿自检标准*：{h['check_rule']}" if h.get("check_rule") else ""
            ex = f"  \n  *反例/避坑*：{h['anti_pattern']}" if h.get("anti_pattern") else ""
            lines.append(
                f"- **[{h['id']}] {badge}｜{h['title']}**（触发 {rep} 次｜{src}｜范围：`{h.get('scope', 'global')}`）  \n"
                f"  *具体要求*：{h['rule']}{chk}{ex}"
            )
        lines.append("")

    (memory_dir / "work_habits.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def init_or_bootstrap(
    memory_dir: pathlib.Path,
    preset: str = "auto",
    profile_name: str | None = None,
    extra_roots: list[pathlib.Path] | None = None,
    preset_file: pathlib.Path | None = None,
) -> dict[str, Any]:
    """Initialize store; when preset=='auto', auto-detects best domain packs from local recent sessions."""
    store = load_store(memory_dir)
    detected_presets: list[str] = []

    if preset_file and preset_file.exists():
        pdata = json.loads(preset_file.read_text(encoding="utf-8"))
        for dk, dv in pdata.get("domains", {}).items():
            store["domains"][dk] = {"title": dv["title"], "keywords": list(dv.get("keywords", []))}
        store["preset"] = pdata.get("name", preset_file.stem)
        detected_presets.append(store["preset"])
    elif preset == "auto":
        # Lightweight local read-only scan of recent transcripts to detect user's work domains
        files = discover_transcript_files(extra_roots=extra_roots, lookback_hours=168)
        sample_blob = "\n".join(
            msg for fp in files[:12] for msg in _extract_user_texts_from_jsonl(fp)[:30]
        ).lower()
        for pname, pdomains in BUILTIN_PRESETS.items():
            if pname == "general":
                continue
            hits = sum(
                1 for meta in pdomains.values() for kw in meta.get("keywords", []) if kw.lower() in sample_blob
            )
            if hits >= 2:
                detected_presets.append(pname)
                for dk, dv in pdomains.items():
                    store["domains"].setdefault(dk, {"title": dv["title"], "keywords": list(dv["keywords"])})
        store["preset"] = "+".join(detected_presets) if detected_presets else "general"
    else:
        resolved_preset = PRESET_ALIASES.get(preset, preset)
        if resolved_preset not in BUILTIN_PRESETS:
            raise ValueError(f"Unknown preset '{preset}'. Choose from: auto, {', '.join(BUILTIN_PRESETS)}")
        for dk, dv in BUILTIN_PRESETS[resolved_preset].items():
            store["domains"].setdefault(dk, {"title": dv["title"], "keywords": list(dv["keywords"])})
        store["preset"] = resolved_preset
        detected_presets.append(resolved_preset)

    if profile_name:
        store["profile_name"] = profile_name

    save_and_render(memory_dir, store)
    return {
        "status": "INITIALIZED",
        "memory_dir": str(memory_dir),
        "preset": store["preset"],
        "detected_presets": detected_presets,
        "domains": list(store["domains"].keys()),
        "habits_count": len(store["habits"]),
    }


def add_custom_domain(memory_dir: pathlib.Path, key: str, title: str, keywords: list[str]) -> dict[str, Any]:
    clean_key = re.sub(r"[^a-z0-9_]+", "_", key.strip().lower()).strip("_")
    if not clean_key:
        raise ValueError("Domain key must contain ASCII letters or digits.")
    store = load_store(memory_dir)
    backup_store(memory_dir, f"add_domain_{clean_key}")
    existing = store["domains"].get(clean_key, {"title": title.strip(), "keywords": []})
    existing["title"] = title.strip() or existing["title"]
    existing["keywords"] = sorted(set(existing.get("keywords", [])) | {k.strip().lower() for k in keywords if k.strip()})
    store["domains"][clean_key] = existing
    save_and_render(memory_dir, store)
    return {"status": "OK", "domain": clean_key, "meta": existing}


def add_or_reinforce_habit(
    memory_dir: pathlib.Path,
    *,
    domain: str,
    title: str,
    rule: str,
    check_rule: str = "",
    anti_pattern: str = "",
    priority: str = "preference",
    scope: str = "global",
    source: str = "manual",
    tags: list[str] | None = None,
) -> dict[str, Any]:
    store = load_store(memory_dir)
    clean_domain = re.sub(r"[^a-z0-9_]+", "_", domain.strip().lower()).strip("_") or "general"
    # Dynamically register new domain if user introduces a fresh work category
    if clean_domain not in store["domains"]:
        store["domains"][clean_domain] = {
            "title": f"自定义工作分区（{clean_domain}）",
            "keywords": sorted(set(t.strip().lower() for t in (tags or []) if t.strip()) | {clean_domain}),
        }

    backup_store(memory_dir, "before_add")

    clean_title = redact_sensitive(title.strip())
    clean_rule = redact_sensitive(rule.strip())
    clean_check = redact_sensitive(check_rule.strip())
    clean_anti = redact_sensitive(anti_pattern.strip())
    norm_tags = sorted(set(t.strip().lower() for t in (tags or []) if t.strip()))

    matched = None
    for h in store["habits"]:
        if h.get("archived"):
            continue
        if h.get("domain") == clean_domain:
            sim_t = text_similarity(h["title"], clean_title)
            sim_r = text_similarity(h["rule"], clean_rule)
            if sim_t >= 0.65 or sim_r >= 0.70 or h["title"].strip().lower() == clean_title.lower():
                matched = h
                break

    if matched is not None:
        matched["repeat_count"] = int(matched.get("repeat_count", 1)) + 1
        matched["rule"] = clean_rule
        if clean_check:
            matched["check_rule"] = clean_check
        if clean_anti:
            matched["anti_pattern"] = clean_anti
        matched["tags"] = sorted(set(matched.get("tags", [])) | set(norm_tags))
        matched["updated_at"] = today_iso()
        if priority == "hard" or matched["repeat_count"] >= 2:
            matched["priority"] = "hard"
            matched["promoted_notice"] = True
        action = "reinforced"
        entry = matched
    else:
        hid = f"HB-{len(store['habits']) + 1:03d}"
        entry = {
            "id": hid,
            "domain": clean_domain,
            "title": clean_title,
            "rule": clean_rule,
            "check_rule": clean_check or f"确认成品严格满足：{clean_title}",
            "anti_pattern": clean_anti,
            "priority": priority,
            "scope": scope,
            "source": source,
            "tags": norm_tags,
            "repeat_count": 1,
            "created_at": today_iso(),
            "updated_at": today_iso(),
            "archived": False,
        }
        store["habits"].append(entry)
        action = "created"

    store["version"] = int(store.get("version", 1)) + 1
    save_and_render(memory_dir, store)
    return {"action": action, "version": store["version"], "habit": entry}


def recall_habits(
    memory_dir: pathlib.Path,
    query_text: str,
    domains: list[str] | None = None,
    top_k: int = 8,
    include_all_hard: bool = True,
) -> dict[str, Any]:
    store = load_store(memory_dir)
    active = [h for h in store.get("habits", []) if not h.get("archived")]
    if not active:
        return {"count": 0, "target_domains": [], "habits": []}

    target_domains = set(domains or [])
    if not target_domains and query_text:
        inferred = infer_domain(query_text, store["domains"])
        target_domains.add(inferred)
        target_domains.update({"documents_and_reports", "tone_and_taboos", "workflow_and_files", "general"})

    docs: list[tuple[dict[str, Any], list[str]]] = []
    for h in active:
        blob = f"{h['title']} {h['rule']} {h.get('check_rule', '')} {h.get('anti_pattern', '')} {' '.join(h.get('tags', []))} {h['domain']}"
        docs.append((h, tokenize(blob)))

    q_tokens = tokenize(query_text)
    n_docs = len(docs)
    avgdl = sum(len(t) for _, t in docs) / max(1, n_docs)
    df: Counter[str] = Counter()
    for _, toks in docs:
        for tok in set(toks):
            df[tok] += 1

    k1, b = 1.5, 0.75
    scored: list[tuple[float, dict[str, Any]]] = []
    for h, toks in docs:
        tf = Counter(toks)
        dl = len(toks)
        score = 0.0
        for qt in q_tokens:
            if qt not in tf:
                continue
            idf = math.log((n_docs - df[qt] + 0.5) / (df[qt] + 0.5) + 1.0)
            score += idf * ((tf[qt] * (k1 + 1.0)) / (tf[qt] + k1 * (1.0 - b + b * dl / max(1.0, avgdl))))
        if h["domain"] in target_domains:
            score += 1.5
        if h.get("priority") == "hard":
            score += 2.0
        if score > 0 or (include_all_hard and h.get("priority") == "hard" and h["domain"] in target_domains):
            scored.append((round(score, 4), h))

    scored.sort(key=lambda x: (x[0], int(x[1].get("repeat_count", 1))), reverse=True)
    selected = [{"score": sc, **h} for sc, h in scored[:top_k]]
    return {"count": len(selected), "target_domains": sorted(target_domains), "habits": selected}


def build_guidance_block(memory_dir: pathlib.Path, task_desc: str, domains: list[str] | None = None, top_k: int = 12) -> dict[str, Any]:
    """Generate a structured pre-execution guidance prompt block to steer the LLM autonomously."""
    recalled = recall_habits(memory_dir, task_desc, domains=domains, top_k=top_k, include_all_hard=True)
    habits = recalled["habits"]
    hard = [h for h in habits if h.get("priority") == "hard"]
    prefs = [h for h in habits if h.get("priority") != "hard"]
    anti = [h for h in habits if h.get("anti_pattern")]

    lines = [
        f"# 本次任务个性化规范指引（Task: {task_desc}）",
        f"> 自动匹配领域：`{', '.join(recalled.get('target_domains', []))}` ｜ 命中经验：{len(habits)} 条",
        "",
    ]
    if not habits:
        lines.append("- （当前本地习惯库尚未记录该类任务的专属经验；本次执行中若用户给出可复用要求，请主动提醒沉淀。）")
    else:
        if hard:
            lines.append("## 🔴 必守硬规矩（不可违背，严禁重犯老错）")
            for h in hard:
                lines.append(f"- **[{h['id']}] {h['title']}**：{h['rule']}")
            lines.append("")
        if prefs:
            lines.append("## 🟡 优先遵循的个性化偏好")
            for h in prefs:
                lines.append(f"- **[{h['id']}] {h['title']}**：{h['rule']}")
            lines.append("")
        if anti:
            lines.append("## 🚫 历史踩坑禁区（执行前务必规避）")
            for h in anti:
                lines.append(f"- **{h['title']}**：{h['anti_pattern']}")
            lines.append("")
        lines.append("## ✅ 交稿前逐项自检标准")
        for h in habits:
            lines.append(f"- [ ] `{h['id']}` {h.get('check_rule') or h['rule']}")

    return {
        "count": len(habits),
        "target_domains": recalled.get("target_domains", []),
        "hard_count": len(hard),
        "preference_count": len(prefs),
        "markdown": "\n".join(lines).rstrip(),
    }


def build_checklist(memory_dir: pathlib.Path, task_desc: str, domains: list[str] | None = None) -> dict[str, Any]:
    recalled = recall_habits(memory_dir, task_desc, domains=domains, top_k=15, include_all_hard=True)
    items = []
    for idx, h in enumerate(recalled["habits"], start=1):
        items.append({
            "index": idx,
            "id": h["id"],
            "domain": h["domain"],
            "priority": h["priority"],
            "title": h["title"],
            "check_rule": h.get("check_rule") or h["rule"],
            "anti_pattern": h.get("anti_pattern", ""),
        })
    md_lines = [f"# 交稿前个人成品自检清单（任务：{task_desc}）", ""]
    if not items:
        md_lines.append("- （当前尚无匹配的已固化习惯条目）")
    for it in items:
        tag = "【必检硬规矩】" if it["priority"] == "hard" else "【偏好检查】"
        md_lines.append(f"- [ ] {tag} **{it['title']}**（`{it['id']}`）：{it['check_rule']}")
        if it["anti_pattern"]:
            md_lines.append(f"  - 避坑核查：{it['anti_pattern']}")
    return {"count": len(items), "items": items, "markdown": "\n".join(md_lines)}


def _extract_user_texts_from_jsonl(path: pathlib.Path) -> list[str]:
    """Read-only parser supporting Antigravity, Codex, and Claude Code JSONL transcripts."""
    texts: list[str] = []
    seen_in_file: set[str] = set()
    try:
        raw_lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except Exception:
        return texts
    for line in raw_lines:
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue
        top_type = str(obj.get("type") or "").lower()
        role = str(obj.get("role") or top_type).lower()
        if top_type in {"planner_response", "generic", "system_message", "assistant", "tool_result", "system"}:
            continue
        if str(obj.get("source") or "").upper() == "MODEL":
            continue
        candidates: list[str] = []
        if role in {"user", "user_input", "human"}:
            for k in ("text", "content", "message", "prompt"):
                v = obj.get(k)
                if isinstance(v, str) and v.strip():
                    candidates.append(v)
                elif isinstance(v, dict) and isinstance(v.get("content"), str):
                    candidates.append(v["content"])
                elif isinstance(v, list):
                    for part in v:
                        if isinstance(part, dict) and isinstance(part.get("text"), str):
                            candidates.append(part["text"])
        payload = obj.get("payload") or obj.get("userInput") or obj.get("user_input")
        if isinstance(payload, dict):
            p_role = str(payload.get("role") or payload.get("type") or "").lower()
            is_user_envelope = (
                p_role in {"user", "user_message"}
                or ("userInput" in obj or "user_input" in obj)
            )
            if is_user_envelope and not role.startswith("assistant"):
                for k in ("text", "content", "message", "userResponse"):
                    v = payload.get(k)
                    if isinstance(v, str) and v.strip():
                        candidates.append(v)
                    elif isinstance(v, list):
                        for part in v:
                            if isinstance(part, dict) and isinstance(part.get("text"), str):
                                candidates.append(part["text"])
        for c in candidates:
            m = re.search(r"<USER_REQUEST>(.*?)</USER_REQUEST>", c, re.S)
            if m:
                c = m.group(1)
            c_clean = c.strip()
            if not c_clean or len(c_clean) < 6 or len(c_clean) > 1200:
                continue
            low = c_clean.lower()
            if c_clean.startswith((
                "<SYSTEM_MESSAGE>",
                "<CONTEXT_SUMMARY>",
                "<environment_context>",
                "<send_user_message_question_reply>",
                "{",
                "# ",
                "assistant:",
                "[",
            )) or "progress_state.json" in low or "agents.md" in low or "context_summary" in low:
                continue
            if c_clean in seen_in_file:
                continue
            seen_in_file.add(c_clean)
            texts.append(c_clean)
    return texts


def discover_transcript_files(extra_roots: list[pathlib.Path] | None = None, lookback_hours: int = 24) -> list[pathlib.Path]:
    cutoff = dt.datetime.now().timestamp() - lookback_hours * 3600
    roots: list[pathlib.Path] = list(extra_roots or [])
    if not roots:
        home = pathlib.Path.home()
        for cand in (
            home / ".gemini/antigravity/brain",
            home / ".codex/sessions",
            home / ".codex/archived_sessions",
            home / ".claude/projects",
        ):
            if cand.exists():
                roots.append(cand)

    found: list[pathlib.Path] = []
    for root in roots:
        if not root.exists():
            continue
        if root.is_file():
            if root.stat().st_mtime >= cutoff:
                found.append(root)
            continue
        for p in root.rglob("*.jsonl"):
            if p.name == "transcript.jsonl" or any(seg in p.parts for seg in ("sessions", "archived_sessions", "projects")):
                try:
                    if p.stat().st_mtime >= cutoff:
                        found.append(p)
                except OSError:
                    continue
    return sorted(set(found))


def mine_daily_candidates(
    memory_dir: pathlib.Path,
    lookback_hours: int = 24,
    extra_roots: list[pathlib.Path] | None = None,
) -> dict[str, Any]:
    store = load_store(memory_dir)
    known_hashes = set(store.get("mined_hashes", []))
    files = discover_transcript_files(extra_roots=extra_roots, lookback_hours=lookback_hours)

    # Also dynamically detect if new builtin domain presets suddenly appear in user's work
    all_user_text: list[str] = []
    raw_signals: list[dict[str, Any]] = []
    for fpath in files:
        for msg in _extract_user_texts_from_jsonl(fpath):
            all_user_text.append(msg)
            for sent in re.split(r"[。\n！？!?]+", msg):
                s = sent.strip()
                if len(s) < 8 or len(s) > 260:
                    continue
                if s.lower().startswith(("assistant:", "system:", "[", "<")):
                    continue
                matched_cues = [m.group(0) for p in CORRECTION_CUES if (m := p.search(s))]
                if not matched_cues:
                    continue
                redacted = redact_sensitive(s)
                sig_hash = hashlib.sha256(redacted.encode("utf-8")).hexdigest()[:16]
                if sig_hash in known_hashes:
                    continue
                raw_signals.append({
                    "hash": sig_hash,
                    "text": redacted,
                    "cues": sorted(set(matched_cues)),
                    "source_file": fpath.name,
                })

    # Adaptive local evolution: auto-unlock relevant domain buckets from user's own recent chats
    joined_low = "\n".join(all_user_text).lower()
    newly_unlocked_domains: list[str] = []
    for pname, pdomains in BUILTIN_PRESETS.items():
        if pname == "general":
            continue
        for dk, dv in pdomains.items():
            if dk in store["domains"]:
                continue
            hits = sum(1 for kw in dv.get("keywords", []) if kw.lower() in joined_low)
            if hits >= 2:
                store["domains"][dk] = {"title": dv["title"], "keywords": list(dv["keywords"])}
                newly_unlocked_domains.append(dk)
    if newly_unlocked_domains:
        save_and_render(memory_dir, store)

    for sig in raw_signals:
        sig["domain"] = infer_domain(sig["text"], store["domains"])

    clusters: list[dict[str, Any]] = []
    for sig in raw_signals:
        merged = False
        for cl in clusters:
            if cl["domain"] == sig["domain"] and text_similarity(cl["rule"], sig["text"]) >= 0.50:
                cl["occurrences"] += 1
                cl["hashes"].append(sig["hash"])
                merged = True
                break
        if not merged:
            clusters.append({
                "candidate_id": f"CAND-{len(clusters) + 1:03d}",
                "domain": sig["domain"],
                "title": sig["text"][:32] + ("…" if len(sig["text"]) > 32 else ""),
                "rule": sig["text"],
                "cues": sig["cues"],
                "occurrences": 1,
                "suggested_priority": "hard" if len(sig["cues"]) >= 2 else "preference",
                "hashes": [sig["hash"]],
            })

    for cl in clusters:
        if cl["occurrences"] >= 2:
            cl["suggested_priority"] = "hard"

    clusters.sort(key=lambda x: (-x["occurrences"], x["domain"]))

    staging_dir = memory_dir / "staging"
    staging_dir.mkdir(parents=True, exist_ok=True)
    day = today_iso()
    cand_json_path = staging_dir / f"candidates_{day}.json"
    digest_md_path = staging_dir / f"daily_digest_{day}.md"

    payload = {
        "date": day,
        "generated_at": now_iso(),
        "lookback_hours": lookback_hours,
        "sessions_scanned": len(files),
        "newly_unlocked_domains": newly_unlocked_domains,
        "candidates_count": len(clusters),
        "candidates": clusters,
    }
    cand_json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md = [
        f"# 每日工作习惯自动学习简报（{day}）",
        "",
        f"> **扫描范围**：最近 {lookback_hours} 小时内本机 {len(files)} 份对话记录（100% 本地只读，已自动脱敏隐私与密钥）",
        f"> **新发现可复用习惯候选**：{len(clusters)} 条",
    ]
    if newly_unlocked_domains:
        md.append(f"> **自适应新解锁工作分区**：`{', '.join(newly_unlocked_domains)}`")
    md.append("")

    if not clusters:
        md.append("- 今日对话中未发现新的重复纠错或明确偏好要求，现有习惯库保持稳定。")
    else:
        for cl in clusters:
            badge = "🔴 建议升级硬规矩" if cl["suggested_priority"] == "hard" else "🟡 建议记为偏好"
            md.append(
                f"- **[{cl['candidate_id']}] {badge}｜`{cl['domain']}`**（出现 {cl['occurrences']} 次，信号词：{', '.join(cl['cues'])}）  \n"
                f"  *提炼要求*：{cl['rule']}"
            )
        md.extend([
            "",
            "## 一键采纳（不会覆盖你手写的核心规则，且自动留存回滚快照）",
            f"- 采纳全部：`python3 \"{pathlib.Path(__file__).resolve()}\" adopt --file \"{cand_json_path}\" --all`",
            f"- 仅采纳指定条目：`python3 \"{pathlib.Path(__file__).resolve()}\" adopt --file \"{cand_json_path}\" --ids CAND-001`",
        ])
    digest_md_path.write_text("\n".join(md) + "\n", encoding="utf-8")

    return {
        "status": "OK",
        "sessions_scanned": len(files),
        "newly_unlocked_domains": newly_unlocked_domains,
        "candidates_count": len(clusters),
        "candidates_file": str(cand_json_path),
        "digest_file": str(digest_md_path),
        "candidates": clusters,
    }


def adopt_candidates(
    memory_dir: pathlib.Path,
    candidates_file: pathlib.Path,
    ids: list[str] | None = None,
    adopt_all: bool = False,
) -> dict[str, Any]:
    data = json.loads(candidates_file.read_text(encoding="utf-8"))
    candidates = data.get("candidates", [])
    chosen = candidates if adopt_all else [c for c in candidates if c["candidate_id"] in set(ids or [])]
    if not chosen:
        return {"status": "NOOP", "adopted": 0, "results": []}

    results = []
    adopted_hashes: list[str] = []
    for c in chosen:
        res = add_or_reinforce_habit(
            memory_dir,
            domain=c["domain"],
            title=c["title"],
            rule=c["rule"],
            check_rule=c.get("check_rule", ""),
            anti_pattern=c.get("anti_pattern", ""),
            priority=c.get("suggested_priority", "preference"),
            source="daily_mine",
            tags=c.get("cues", []),
        )
        results.append(res)
        adopted_hashes.extend(c.get("hashes", []))

    store = load_store(memory_dir)
    store["mined_hashes"] = sorted(set(store.get("mined_hashes", [])) | set(adopted_hashes))[-2000:]
    save_and_render(memory_dir, store)
    return {"status": "ADOPTED", "adopted": len(results), "results": results}


def rollback_latest(memory_dir: pathlib.Path) -> dict[str, Any]:
    bdir = memory_dir / "backups"
    backups = sorted(bdir.glob("habits_store_*.json")) if bdir.exists() else []
    if not backups:
        return {"status": "NO_BACKUP", "detail": "No backup snapshots found."}
    latest = backups[-1]
    restored = json.loads(latest.read_text(encoding="utf-8"))
    save_and_render(memory_dir, restored)
    return {"status": "ROLLED_BACK", "restored_from": str(latest), "version": restored.get("version", 1)}


def build_launchd_plist(script_path: pathlib.Path, memory_dir: pathlib.Path, hour: int, minute: int) -> str:
    log_path = memory_dir / "daily_mine.log"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>{LAUNCHD_LABEL}</string>
    <key>ProgramArguments</key>
    <array>
        <string>{sys.executable}</string>
        <string>{script_path.resolve()}</string>
        <string>--memory-dir</string>
        <string>{memory_dir.resolve()}</string>
        <string>mine-daily</string>
        <string>--lookback-hours</string>
        <string>24</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>{hour}</integer>
        <key>Minute</key>
        <integer>{minute}</integer>
    </dict>
    <key>StandardOutPath</key>
    <string>{log_path}</string>
    <key>StandardErrorPath</key>
    <string>{log_path}</string>
    <key>RunAtLoad</key>
    <false/>
</dict>
</plist>
"""


def build_cron_line(script_path: pathlib.Path, memory_dir: pathlib.Path, hour: int, minute: int) -> str:
    log_path = memory_dir / "daily_mine.log"
    return (
        f"{minute} {hour} * * * {sys.executable} \"{script_path.resolve()}\" "
        f"--memory-dir \"{memory_dir.resolve()}\" mine-daily --lookback-hours 24 "
        f">> \"{log_path}\" 2>&1 {CRON_MARKER}"
    )


def build_windows_schtasks_args(script_path: pathlib.Path, memory_dir: pathlib.Path, hour: int, minute: int) -> list[str]:
    tr_cmd = (
        f'"{sys.executable}" "{script_path.resolve()}" '
        f'--memory-dir "{memory_dir.resolve()}" mine-daily --lookback-hours 24'
    )
    return [
        "schtasks",
        "/Create",
        "/SC",
        "DAILY",
        "/TN",
        WIN_TASK_NAME,
        "/TR",
        tr_cmd,
        "/ST",
        f"{hour:02d}:{minute:02d}",
        "/F",
    ]


def _normalize_platform(target_platform: str | None) -> str:
    if target_platform and target_platform != "auto":
        low = target_platform.lower()
        if low in {"mac", "macos", "darwin"}:
            return "darwin"
        if low in {"win", "win32", "windows"}:
            return "windows"
        return "linux"
    sys_name = platform.system().lower()
    if sys_name == "darwin":
        return "darwin"
    if sys_name == "windows" or sys.platform == "win32":
        return "windows"
    return "linux"


def install_schedule(
    memory_dir: pathlib.Path,
    hour: int,
    minute: int,
    dry_run: bool = False,
    target_platform: str | None = None,
) -> dict[str, Any]:
    sys_name = _normalize_platform(target_platform)
    script_path = pathlib.Path(__file__)
    if sys_name == "darwin":
        plist_content = build_launchd_plist(script_path, memory_dir, hour, minute)
        plist_path = pathlib.Path.home() / "Library/LaunchAgents" / f"{LAUNCHD_LABEL}.plist"
        if dry_run:
            return {"status": "DRY_RUN", "platform": "macos-launchd", "plist_path": str(plist_path), "plist": plist_content}
        plist_path.parent.mkdir(parents=True, exist_ok=True)
        plist_path.write_text(plist_content, encoding="utf-8")
        subprocess.run(["launchctl", "unload", str(plist_path)], capture_output=True)
        res = subprocess.run(["launchctl", "load", str(plist_path)], capture_output=True, text=True)
        return {
            "status": "INSTALLED" if res.returncode == 0 else "WRITTEN_LOAD_WARN",
            "platform": "macos-launchd",
            "plist_path": str(plist_path),
            "schedule": f"每日 {hour:02d}:{minute:02d} 自动只读挖掘最近 24h 习惯候选",
            "stderr": res.stderr.strip(),
        }
    if sys_name == "windows":
        args = build_windows_schtasks_args(script_path, memory_dir, hour, minute)
        cmd_str = " ".join(args)
        if dry_run:
            return {
                "status": "DRY_RUN",
                "platform": "windows-schtasks",
                "task_name": WIN_TASK_NAME,
                "command": args,
                "command_str": cmd_str,
            }
        res = subprocess.run(args, capture_output=True, text=True)
        return {
            "status": "INSTALLED" if res.returncode == 0 else "SCHTASKS_ERROR",
            "platform": "windows-schtasks",
            "task_name": WIN_TASK_NAME,
            "schedule": f"每日 {hour:02d}:{minute:02d} 自动只读挖掘最近 24h 习惯候选",
            "command_str": cmd_str,
            "stderr": res.stderr.strip(),
        }
    cron_line = build_cron_line(script_path, memory_dir, hour, minute)
    if dry_run:
        return {"status": "DRY_RUN", "platform": "cron", "cron_line": cron_line}
    cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    lines = [ln for ln in (cur.stdout.splitlines() if cur.returncode == 0 else []) if CRON_MARKER not in ln]
    lines.append(cron_line)
    proc = subprocess.run(["crontab", "-"], input="\n".join(lines) + "\n", capture_output=True, text=True)
    return {
        "status": "INSTALLED" if proc.returncode == 0 else "CRON_ERROR",
        "platform": "cron",
        "cron_line": cron_line,
        "stderr": proc.stderr.strip(),
    }


def uninstall_schedule(target_platform: str | None = None) -> dict[str, Any]:
    sys_name = _normalize_platform(target_platform)
    if sys_name == "darwin":
        plist_path = pathlib.Path.home() / "Library/LaunchAgents" / f"{LAUNCHD_LABEL}.plist"
        if plist_path.exists():
            subprocess.run(["launchctl", "unload", str(plist_path)], capture_output=True)
            plist_path.unlink(missing_ok=True)
            return {"status": "UNINSTALLED", "platform": "macos-launchd", "plist_path": str(plist_path)}
        return {"status": "NOT_INSTALLED", "platform": "macos-launchd", "plist_path": str(plist_path)}
    if sys_name == "windows":
        res = subprocess.run(["schtasks", "/Delete", "/TN", WIN_TASK_NAME, "/F"], capture_output=True, text=True)
        return {
            "status": "UNINSTALLED" if res.returncode == 0 else "NOT_INSTALLED",
            "platform": "windows-schtasks",
            "task_name": WIN_TASK_NAME,
        }
    cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    if cur.returncode != 0:
        return {"status": "NOT_INSTALLED", "platform": "cron"}
    kept = [ln for ln in cur.stdout.splitlines() if CRON_MARKER not in ln]
    subprocess.run(["crontab", "-"], input=("\n".join(kept) + "\n") if kept else "", capture_output=True, text=True)
    return {"status": "UNINSTALLED", "platform": "cron"}


DEFAULT_ANTIGRAVITY_RULE = """---
trigger: always_on
---

# Habit-Evolver 通用个性化经验学习自动规则

制作或修改文档、报告、视频、动效、表格、PPT、产品原型、网页或代码时（纯闲聊跳过）：
1. 若本机 `~/.habit-evolver/habits_store.json` 存在且含活跃条目，开工前先运行 `python3 ~/.agents/skills/habit-evolver/scripts/habit_evolver.py guide --task "<本轮任务>"`，严格遵守命中的 `🔴 必守硬规矩`、`🟡 偏好` 与 `🚫 历史踩坑禁区`。
2. 交稿前运行 `checklist` 对照个人验收标准核对，不达标先自行修好。
3. 用户明确说“记住 / 以后一律 / 下次不要再……”时，抽象为无敏感数据的通用规则调用 `add` 持久化（同类纠错 ≥2 次自动升硬规矩）。
"""

DEFAULT_CURSOR_MDC = """---
description: Habit-Evolver local personal deliverable standards & self-evolution workflow
alwaysApply: true
---

# Habit-Evolver — Local Experience-Learning Rule (Cursor)

When creating, editing, or reviewing recurring deliverables (documents, slides, spreadsheets, videos, web UI, or code), if `~/.habit-evolver/habits_store.json` exists:
1. Run `python3 ~/.agents/skills/habit-evolver/scripts/habit_evolver.py guide --task "<task>" --top-k 10` before starting and follow matched Hard Rules & Preferences.
2. Run `checklist --task "<task>"` before handoff and fix misses first.
3. Persist explicit standing rules via `habit_evolver.py add` (never store secrets or client confidential data).
"""

DEFAULT_CODEX_BLOCK = (
    f"{CODEX_BLOCK_START}\n"
    "## Habit-Evolver（本地个性化工作习惯自进化规则）\n\n"
    "制作或修改文档、报告、PPT、表格、视频、产品原型、网页或代码交付物时（纯闲聊跳过）：\n"
    "1. 若本机 `~/.habit-evolver/habits_store.json` 存在且含活跃条目，开工前先运行 "
    "`python3 ~/.agents/skills/habit-evolver/scripts/habit_evolver.py guide --task \"<任务描述>\"`，"
    "严格遵守命中的 `🔴 硬规矩` 与 `🟡 偏好`，规避 `🚫 历史踩坑禁区`。\n"
    "2. 交稿前运行 `checklist --task \"<任务描述>\"` 自检不达标项并先行修好。\n"
    "3. 用户明确提出“记住 / 以后一律 / 下次不要再……”时，抽象为无敏感数据的通用规则调用 `habit_evolver.py add` 持久化；同类纠错 ≥2 次自动升硬规矩。\n"
    f"{CODEX_BLOCK_END}\n"
)


def _read_template_or_default(rules_dir: pathlib.Path | None, filename: str, fallback: str) -> str:
    if rules_dir and (rules_dir / filename).exists():
        return (rules_dir / filename).read_text(encoding="utf-8")
    return fallback


def install_native_hooks(
    clients: list[str] | None = None,
    rules_dir: pathlib.Path | None = None,
    home_dir: pathlib.Path | None = None,
) -> dict[str, Any]:
    """Install native auto-trigger rules/hooks across Antigravity, Cursor, Claude Code, and Codex."""
    home = (home_dir or pathlib.Path.home()).expanduser()
    requested = [c.strip().lower() for c in (clients or ["auto"]) if c.strip()]
    auto_mode = "auto" in requested or "all" in requested
    force_all = "all" in requested
    results: dict[str, Any] = {}

    # 1. Antigravity always_on rule
    if force_all or "antigravity" in requested or (auto_mode and ((home / ".gemini").exists() or True)):
        if force_all or "antigravity" in requested or auto_mode:
            rule_path = home / ".gemini/config/rules/habit-evolver.md"
            rule_path.parent.mkdir(parents=True, exist_ok=True)
            content = _read_template_or_default(rules_dir, "antigravity-habit-evolver.md", DEFAULT_ANTIGRAVITY_RULE)
            rule_path.write_text(content, encoding="utf-8")
            results["antigravity"] = {"status": "INSTALLED", "path": str(rule_path)}

    # 2. Cursor native .mdc rule
    if force_all or "cursor" in requested or (auto_mode and (home / ".cursor").exists()):
        mdc_path = home / ".cursor/rules/habit-evolver.mdc"
        mdc_path.parent.mkdir(parents=True, exist_ok=True)
        content = _read_template_or_default(rules_dir, "cursor-habit-evolver.mdc", DEFAULT_CURSOR_MDC)
        mdc_path.write_text(content, encoding="utf-8")
        results["cursor"] = {"status": "INSTALLED", "path": str(mdc_path)}

    # 3. Claude Code native UserPromptSubmit hook (safely merged into ~/.claude/settings.json)
    if force_all or "claude" in requested or (auto_mode and (home / ".claude").exists()):
        settings_path = home / ".claude/settings.json"
        settings_path.parent.mkdir(parents=True, exist_ok=True)
        hook_script = (pathlib.Path(__file__).resolve().parent / "claude_hook.py")
        hook_cmd = f'"{sys.executable}" "{hook_script}"'
        data: dict[str, Any] = {}
        if settings_path.exists():
            try:
                loaded = json.loads(settings_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    data = loaded
            except Exception:
                results["claude"] = {"status": "SKIPPED_INVALID_JSON", "path": str(settings_path)}
                data = None  # type: ignore[assignment]
        if data is not None:
            hooks_obj = data.setdefault("hooks", {})
            if not isinstance(hooks_obj, dict):
                hooks_obj = {}
                data["hooks"] = hooks_obj
            ups = hooks_obj.setdefault("UserPromptSubmit", [])
            if not isinstance(ups, list):
                ups = []
                hooks_obj["UserPromptSubmit"] = ups
            # Remove stale Habit-Evolver hook entries before inserting fresh idempotent entry
            cleaned = []
            for entry in ups:
                if isinstance(entry, dict):
                    inner = entry.get("hooks", [])
                    if isinstance(inner, list) and any(
                        isinstance(h, dict) and CLAUDE_HOOK_MARKER in str(h.get("command", ""))
                        for h in inner
                    ):
                        continue
                cleaned.append(entry)
            cleaned.append({
                "matcher": "*",
                "hooks": [{"type": "command", "command": hook_cmd, "timeout": 5}],
            })
            hooks_obj["UserPromptSubmit"] = cleaned
            settings_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            results["claude"] = {"status": "INSTALLED", "path": str(settings_path), "command": hook_cmd}

    # 4. OpenAI Codex global AGENTS.md marker-bounded block (never touches user's existing rules)
    if force_all or "codex" in requested or (auto_mode and (home / ".codex").exists()):
        agents_path = home / ".codex/AGENTS.md"
        agents_path.parent.mkdir(parents=True, exist_ok=True)
        block = _read_template_or_default(rules_dir, "codex-agents-block.md", DEFAULT_CODEX_BLOCK).strip()
        existing = agents_path.read_text(encoding="utf-8") if agents_path.exists() else ""
        pattern = re.compile(re.escape(CODEX_BLOCK_START) + r".*?" + re.escape(CODEX_BLOCK_END), re.S)
        if pattern.search(existing):
            updated = pattern.sub(block, existing)
            agents_path.write_text(updated, encoding="utf-8")
            results["codex"] = {"status": "UPDATED", "path": str(agents_path)}
        elif "habit-evolver" in existing.lower() and "codex" not in requested:
            results["codex"] = {"status": "ALREADY_CONFIGURED", "path": str(agents_path)}
        else:
            sep = "\n\n" if existing.strip() else ""
            agents_path.write_text(existing.rstrip() + sep + block + "\n", encoding="utf-8")
            results["codex"] = {"status": "INSTALLED", "path": str(agents_path)}

    return {"status": "OK", "hooks": results}


def uninstall_native_hooks(home_dir: pathlib.Path | None = None) -> dict[str, Any]:
    """Cleanly remove Habit-Evolver hooks/rules without disturbing user's other client settings."""
    home = (home_dir or pathlib.Path.home()).expanduser()
    removed: dict[str, str] = {}

    for key, path in (
        ("antigravity", home / ".gemini/config/rules/habit-evolver.md"),
        ("cursor", home / ".cursor/rules/habit-evolver.mdc"),
    ):
        if path.exists():
            path.unlink(missing_ok=True)
            removed[key] = f"removed:{path}"

    settings_path = home / ".claude/settings.json"
    if settings_path.exists():
        try:
            data = json.loads(settings_path.read_text(encoding="utf-8"))
            ups = data.get("hooks", {}).get("UserPromptSubmit", []) if isinstance(data, dict) else []
            if isinstance(ups, list):
                kept = [
                    e for e in ups
                    if not (
                        isinstance(e, dict)
                        and isinstance(e.get("hooks"), list)
                        and any(isinstance(h, dict) and CLAUDE_HOOK_MARKER in str(h.get("command", "")) for h in e["hooks"])
                    )
                ]
                if len(kept) != len(ups):
                    data["hooks"]["UserPromptSubmit"] = kept
                    settings_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                    removed["claude"] = f"cleaned:{settings_path}"
        except Exception:
            pass

    agents_path = home / ".codex/AGENTS.md"
    if agents_path.exists():
        existing = agents_path.read_text(encoding="utf-8")
        pattern = re.compile(r"\n*" + re.escape(CODEX_BLOCK_START) + r".*?" + re.escape(CODEX_BLOCK_END) + r"\n*", re.S)
        if pattern.search(existing):
            cleaned = pattern.sub("\n", existing).strip()
            agents_path.write_text((cleaned + "\n") if cleaned else "", encoding="utf-8")
            removed["codex"] = f"cleaned:{agents_path}"

    return {"status": "OK", "removed": removed}


def _extract_json_object_from_text(text: str) -> dict[str, Any]:
    raw = text.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.S | re.I)
    if fence:
        raw = fence.group(1)
    else:
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end > start:
            raw = raw[start : end + 1]
    obj = json.loads(raw)
    if not isinstance(obj, dict):
        raise ValueError("Semantic model response is not a JSON object.")
    return obj


def semantic_mine_candidates(
    memory_dir: pathlib.Path,
    lookback_hours: int = 24,
    extra_roots: list[pathlib.Path] | None = None,
    base_url: str = "http://127.0.0.1:11434/v1",
    model: str = "qwen2.5:7b",
    api_key_env: str = "OPENAI_API_KEY",
    allow_remote: bool = False,
    export_prompt_only: bool = False,
    timeout: int = 90,
    max_messages: int = 60,
) -> dict[str, Any]:
    """Optional semantic distillation catching subtle style/taste preferences beyond keyword cues.

    Privacy firewall:
    - Redacts all PII/credentials BEFORE building the prompt.
    - Defaults to offline localhost Ollama (http://127.0.0.1:11434/v1).
    - Blocks any non-localhost endpoint unless --allow-remote is explicitly passed.
    - Supports --export-prompt-only (zero HTTP call) so any user can run it in their AI client.
    """
    store = load_store(memory_dir)
    files = discover_transcript_files(extra_roots=extra_roots, lookback_hours=lookback_hours)

    redacted_msgs: list[str] = []
    seen_msgs: set[str] = set()
    for fpath in files:
        for msg in _extract_user_texts_from_jsonl(fpath):
            redacted = redact_sensitive(msg).strip()
            if len(redacted) < 10 or redacted in seen_msgs:
                continue
            seen_msgs.add(redacted)
            redacted_msgs.append(redacted[:420])
            if len(redacted_msgs) >= max_messages:
                break
        if len(redacted_msgs) >= max_messages:
            break

    domain_keys = list(store.get("domains", {}).keys())
    existing_titles = [h["title"] for h in store.get("habits", []) if not h.get("archived")][:40]

    sys_prompt = (
        "You are a privacy-first personal workflow analyst. Extract ONLY reusable, abstract work habits, "
        "formatting/aesthetic/structure standards, and recurring pitfall guards from the redacted user messages below. "
        "Capture subtle preferences even when the user did not use explicit keywords like 'remember' or 'never'. "
        "Ignore one-off project facts, secrets, client names, or trivial chatter. "
        f"Valid domain keys: {', '.join(domain_keys)}. "
        'Return strictly valid JSON: {"habits": [{"domain": "...", "title": "...", "rule": "...", '
        '"check_rule": "...", "anti_pattern": "...", "priority": "preference"|"hard", "evidence_count": 1}]}'
    )
    user_prompt = (
        "Already stored habit titles (skip exact duplicates unless strengthened):\n"
        + ("\n".join(f"- {t}" for t in existing_titles) if existing_titles else "- (none yet)")
        + "\n\nRedacted recent user messages:\n"
        + ("\n".join(f"{i + 1}. {m}" for i, m in enumerate(redacted_msgs)) if redacted_msgs else "(no recent messages)")
    )

    staging_dir = memory_dir / "staging"
    staging_dir.mkdir(parents=True, exist_ok=True)
    day = today_iso()

    if export_prompt_only:
        prompt_path = staging_dir / f"semantic_prompt_{day}.md"
        prompt_md = (
            f"# Habit-Evolver 语义习惯精炼提示词（{day}）\n\n"
            f"> 扫描近 {lookback_hours} 小时内 {len(files)} 份本地对话，已提取并脱敏 {len(redacted_msgs)} 条用户发言。\n"
            "> 将下方内容直接发送给你的 AI 客户端，即可提炼隐藏审美、结构与风格习惯（零外部 API 调用）。\n\n"
            "## System Instruction\n\n"
            f"{sys_prompt}\n\n"
            "## Redacted User Transcript Digest\n\n"
            f"{user_prompt}\n"
        )
        prompt_path.write_text(prompt_md, encoding="utf-8")
        return {
            "status": "PROMPT_EXPORTED",
            "sessions_scanned": len(files),
            "messages_included": len(redacted_msgs),
            "prompt_file": str(prompt_path),
        }

    if not redacted_msgs:
        return {
            "status": "NO_MESSAGES",
            "sessions_scanned": len(files),
            "candidates_count": 0,
            "candidates": [],
        }

    parsed_url = urllib.parse.urlparse(base_url)
    host = (parsed_url.hostname or "").lower()
    if host not in LOCALHOST_HOSTS and not allow_remote:
        return {
            "status": "REMOTE_BLOCKED",
            "detail": (
                f"Refused non-localhost endpoint '{base_url}' for privacy safety. "
                "Use local Ollama (http://127.0.0.1:11434/v1), pass --export-prompt-only, "
                "or explicitly opt in with --allow-remote."
            ),
        }

    endpoint = base_url.rstrip("/") + "/chat/completions"
    req_body = json.dumps({
        "model": model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    api_key = os.environ.get(api_key_env, "").strip()
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(endpoint, data=req_body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            resp_data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.URLError as exc:
        return {
            "status": "ENDPOINT_UNREACHABLE",
            "endpoint": endpoint,
            "detail": f"Could not reach '{endpoint}': {exc}. Start local Ollama or use --export-prompt-only.",
        }

    content = ""
    choices = resp_data.get("choices") or []
    if choices and isinstance(choices[0], dict):
        msg_obj = choices[0].get("message") or {}
        content = str(msg_obj.get("content") or "")
    parsed = _extract_json_object_from_text(content)
    raw_habits = parsed.get("habits") if isinstance(parsed.get("habits"), list) else []

    candidates: list[dict[str, Any]] = []
    for item in raw_habits:
        if not isinstance(item, dict):
            continue
        title = redact_sensitive(str(item.get("title") or "")).strip()
        rule = redact_sensitive(str(item.get("rule") or "")).strip()
        if len(title) < 4 or len(rule) < 8:
            continue
        dom = str(item.get("domain") or "").strip()
        if dom not in store["domains"]:
            dom = infer_domain(title + " " + rule, store["domains"])
        ev_cnt = max(1, int(item.get("evidence_count") or 1))
        prio = "hard" if (str(item.get("priority", "")).lower() == "hard" or ev_cnt >= 2) else "preference"
        sig_hash = hashlib.sha256(f"sem:{dom}:{rule}".encode("utf-8")).hexdigest()[:16]
        candidates.append({
            "candidate_id": f"SEM-{len(candidates) + 1:03d}",
            "domain": dom,
            "title": title[:60],
            "rule": rule,
            "check_rule": redact_sensitive(str(item.get("check_rule") or "")).strip(),
            "anti_pattern": redact_sensitive(str(item.get("anti_pattern") or "")).strip(),
            "cues": ["semantic_distill"],
            "occurrences": ev_cnt,
            "suggested_priority": prio,
            "hashes": [sig_hash],
        })

    cand_json_path = staging_dir / f"semantic_candidates_{day}.json"
    digest_md_path = staging_dir / f"semantic_digest_{day}.md"
    payload = {
        "date": day,
        "generated_at": now_iso(),
        "mode": "semantic-mine",
        "model": model,
        "endpoint": endpoint if host in LOCALHOST_HOSTS else "<remote-opted-in>",
        "sessions_scanned": len(files),
        "messages_analyzed": len(redacted_msgs),
        "candidates_count": len(candidates),
        "candidates": candidates,
    }
    cand_json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md = [
        f"# 语义深度复盘习惯简报（{day}）",
        "",
        f"> **模型**：`{model}` ｜ **扫描对话**：{len(files)} 份（脱敏发言 {len(redacted_msgs)} 条）｜ **提炼候选**：{len(candidates)} 条",
        "",
    ]
    if not candidates:
        md.append("- 本次语义复盘未发现新的隐性可复用习惯。")
    else:
        for c in candidates:
            badge = "🔴 建议硬规矩" if c["suggested_priority"] == "hard" else "🟡 建议偏好"
            md.append(f"- **[{c['candidate_id']}] {badge}｜`{c['domain']}`**：**{c['title']}**  \n  *规则*：{c['rule']}")
            if c.get("check_rule"):
                md.append(f"  *自检*：{c['check_rule']}")
        md.extend([
            "",
            "## 一键采纳",
            f"- `python3 \"{pathlib.Path(__file__).resolve()}\" adopt --file \"{cand_json_path}\" --all`",
        ])
    digest_md_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    return {
        "status": "OK",
        "sessions_scanned": len(files),
        "messages_analyzed": len(redacted_msgs),
        "candidates_count": len(candidates),
        "candidates_file": str(cand_json_path),
        "digest_file": str(digest_md_path),
        "candidates": candidates,
    }


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = argparse.ArgumentParser(description="Habit-Evolver: Local adaptive work-habit self-evolution CLI.")
    parser.add_argument("--memory-dir", type=pathlib.Path, default=default_memory_dir())
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Initialize or auto-bootstrap local habit store.")
    p_init.add_argument("--preset", default="auto", help="auto | general | academic-research | business-finance | product-engineering | legal-consulting | content-teaching")
    p_init.add_argument("--preset-file", type=pathlib.Path, default=None)
    p_init.add_argument("--profile-name", default=None)

    p_dom = sub.add_parser("add-domain", help="Add a custom domain bucket tailored to the user's profession.")
    p_dom.add_argument("--key", required=True)
    p_dom.add_argument("--title", required=True)
    p_dom.add_argument("--keywords", nargs="*", default=[])

    p_add = sub.add_parser("add", help="Add or reinforce a confirmed work habit (auto-promotes at >=2 repeats).")
    p_add.add_argument("--domain", required=True)
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--rule", required=True)
    p_add.add_argument("--check-rule", default="")
    p_add.add_argument("--anti-pattern", default="")
    p_add.add_argument("--priority", choices=["preference", "hard"], default="preference")
    p_add.add_argument("--scope", default="global")
    p_add.add_argument("--tags", nargs="*", default=[])

    p_rec = sub.add_parser("recall", help="Recall relevant habits before starting a task.")
    p_rec.add_argument("--query", required=True)
    p_rec.add_argument("--domains", nargs="*", default=[])
    p_rec.add_argument("--top-k", type=int, default=8)

    p_gd = sub.add_parser("guide", help="Generate a structured task guidance block steering the LLM before execution.")
    p_gd.add_argument("--task", required=True)
    p_gd.add_argument("--domains", nargs="*", default=[])
    p_gd.add_argument("--top-k", type=int, default=12)

    p_chk = sub.add_parser("checklist", help="Generate pre-delivery self-check list for a task.")
    p_chk.add_argument("--task", required=True)
    p_chk.add_argument("--domains", nargs="*", default=[])

    p_mine = sub.add_parser("mine-daily", help="Read-only scan recent local sessions into a daily staging digest (0-token).")
    p_mine.add_argument("--lookback-hours", type=int, default=24)
    p_mine.add_argument("--roots", nargs="*", type=pathlib.Path, default=[])

    p_sem = sub.add_parser("semantic-mine", help="Optional semantic distillation via local Ollama or exported prompt.")
    p_sem.add_argument("--lookback-hours", type=int, default=24)
    p_sem.add_argument("--roots", nargs="*", type=pathlib.Path, default=[])
    p_sem.add_argument("--base-url", default="http://127.0.0.1:11434/v1")
    p_sem.add_argument("--model", default="qwen2.5:7b")
    p_sem.add_argument("--api-key-env", default="OPENAI_API_KEY")
    p_sem.add_argument("--allow-remote", action="store_true")
    p_sem.add_argument("--export-prompt-only", action="store_true")
    p_sem.add_argument("--timeout", type=int, default=90)
    p_sem.add_argument("--max-messages", type=int, default=60)

    p_ad = sub.add_parser("adopt", help="Adopt selected or all staged candidates into active habits.")
    p_ad.add_argument("--file", required=True, type=pathlib.Path)
    p_ad.add_argument("--ids", nargs="*", default=[])
    p_ad.add_argument("--all", dest="adopt_all", action="store_true")

    sub.add_parser("rollback", help="Rollback habits store to the latest backup snapshot.")

    p_sch = sub.add_parser("install-schedule", help="Install daily local habit mining (macOS launchd / Linux cron / Windows Task Scheduler).")
    p_sch.add_argument("--hour", type=int, default=23)
    p_sch.add_argument("--minute", type=int, default=30)
    p_sch.add_argument("--platform", choices=["auto", "macos", "linux", "windows"], default="auto")
    p_sch.add_argument("--dry-run", action="store_true")

    p_usch = sub.add_parser("uninstall-schedule", help="Remove daily local habit mining schedule.")
    p_usch.add_argument("--platform", choices=["auto", "macos", "linux", "windows"], default="auto")

    p_hk = sub.add_parser("install-hooks", help="Install native auto-trigger rules/hooks across Antigravity, Cursor, Claude Code & Codex.")
    p_hk.add_argument("--clients", nargs="*", default=["auto"], help="auto | all | antigravity | cursor | claude | codex")
    p_hk.add_argument("--rules-dir", type=pathlib.Path, default=None)

    sub.add_parser("uninstall-hooks", help="Cleanly remove Habit-Evolver native rules and hooks.")
    sub.add_parser("status", help="Show active domains, habits summary, and latest daily digest.")

    args = parser.parse_args(argv)

    if args.cmd == "init":
        res = init_or_bootstrap(args.memory_dir, preset=args.preset, profile_name=args.profile_name, preset_file=args.preset_file)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "add-domain":
        res = add_custom_domain(args.memory_dir, args.key, args.title, args.keywords)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "add":
        res = add_or_reinforce_habit(
            args.memory_dir,
            domain=args.domain,
            title=args.title,
            rule=args.rule,
            check_rule=args.check_rule,
            anti_pattern=args.anti_pattern,
            priority=args.priority,
            scope=args.scope,
            tags=args.tags,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "recall":
        res = recall_habits(args.memory_dir, args.query, domains=args.domains or None, top_k=args.top_k)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "guide":
        res = build_guidance_block(args.memory_dir, args.task, domains=args.domains or None, top_k=args.top_k)
        print(res["markdown"])
        return 0

    if args.cmd == "checklist":
        res = build_checklist(args.memory_dir, args.task, domains=args.domains or None)
        print(res["markdown"])
        return 0

    if args.cmd == "mine-daily":
        res = mine_daily_candidates(args.memory_dir, lookback_hours=args.lookback_hours, extra_roots=args.roots or None)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "semantic-mine":
        res = semantic_mine_candidates(
            args.memory_dir,
            lookback_hours=args.lookback_hours,
            extra_roots=args.roots or None,
            base_url=args.base_url,
            model=args.model,
            api_key_env=args.api_key_env,
            allow_remote=args.allow_remote,
            export_prompt_only=args.export_prompt_only,
            timeout=args.timeout,
            max_messages=args.max_messages,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") not in {"REMOTE_BLOCKED", "ENDPOINT_UNREACHABLE"} else 2

    if args.cmd == "adopt":
        res = adopt_candidates(args.memory_dir, args.file, ids=args.ids, adopt_all=args.adopt_all)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "rollback":
        res = rollback_latest(args.memory_dir)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "install-schedule":
        res = install_schedule(
            args.memory_dir,
            hour=args.hour,
            minute=args.minute,
            dry_run=args.dry_run,
            target_platform=args.platform,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "uninstall-schedule":
        print(json.dumps(uninstall_schedule(target_platform=args.platform), indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "install-hooks":
        res = install_native_hooks(clients=args.clients, rules_dir=args.rules_dir)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "uninstall-hooks":
        print(json.dumps(uninstall_native_hooks(), indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "status":
        st = load_store(args.memory_dir)
        staging = args.memory_dir / "staging"
        digests = sorted(staging.glob("daily_digest_*.md")) if staging.exists() else []
        by_dom = Counter(h["domain"] for h in st.get("habits", []) if not h.get("archived"))
        out = {
            "memory_dir": str(args.memory_dir),
            "preset": st.get("preset", "general"),
            "version": st.get("version", 1),
            "updated_at": st.get("updated_at"),
            "domains": list(st.get("domains", {}).keys()),
            "active_habits": sum(by_dom.values()),
            "by_domain": dict(by_dom),
            "latest_digest": str(digests[-1]) if digests else None,
        }
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
