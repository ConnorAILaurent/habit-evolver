---
name: habit-evolver
description: >
  Universal local experience-learning & work-habit self-evolution skill for every domain and deliverable (zero dependencies, 100% private).
  Use when creating, editing, or reviewing ANY deliverable — documents, reports, slides (PPT), spreadsheets, videos, products, web pages,
  code, emails, or other files — so the agent loads a personalized task guidance block before starting, avoids repeating past mistakes,
  self-checks outputs before handoff, captures reusable corrections (auto-promoting repeated corrections to hard rules), and evolves daily.
metadata:
  version: "1.2.0"
---

# Habit-Evolver（全领域通用 · 个人经验与工作习惯自进化技能）

一个面向**所有职业与日常工作场景**的个性化经验学习 Skill。无论你平时处理文件、撰写文档、制作 PPT、整理表格、写周报/研究报告、回复邮件还是写代码，它都能把你在不同对话里反复强调的**格式规范、内容结构、表达语气与文件习惯**沉淀到本地记忆库（`~/.habit-evolver/work_habits.md`），并在后续每一次新对话中自动调用、自检与进化。

- **纯 Python 3.10+ 标准库，零第三方依赖**
- **100% 本地运行，零云端上传，内置隐私与密钥自动脱敏**
- **兼容 Antigravity、Codex、Claude Code、Cursor、Gemini CLI、Windsurf**

## 通用六大底座分区 + 自适应行业生长

安装后默认开箱即用六大通用分区，同时在 `--preset auto` 模式下会根据你自己的本地工作内容自动解锁专属行业分区，也可随时通过 `add-domain` 自由新增任意分区：

| 通用分区代码 | 覆盖日常工作 | 常见个人要求示例 |
|---|---|---|
| `documents_and_reports` | 文档撰写、方案策划、工作/研究报告、Word/PDF | 结论先行、标题编号、中英文字体、段落对齐、摘要结构 |
| `slides_and_visuals` | PPT 汇报、答辩演示、配图与视觉呈现 | 单页信息密度、每页底部结论条、配色克制、禁用花哨特效 |
| `spreadsheets_and_data` | Excel/CSV 表格、统计汇总与数据核对 | 数值单位统一、小数位数固定、表头标明口径、空值处理 |
| `video_and_media` | 视频剪辑、动效、分镜、字幕与音频 | 画幅比例（如 9:20 / 16:9）、节奏字幕、封面与安全区规范 |
| `product_and_web` | 产品原型、网页前端、App 与交互体验 | 审美克制、留白层级、响应式布局、交互细节与验收标准 |
| `code_and_engineering` | 代码实现、脚本开发与工程交付 | 目录归类、清晰注释、先跑测试再交付、版本整洁 |
| `tone_and_taboos` | 写作语气、沟通口吻与绝对禁忌 | 专业克制、拒绝套话与“AI味”、对外邮件礼仪、禁用词 |
| `workflow_and_files` | 文件整理、命名规范与协作流程 | 单一权威版本原地修改、交付前附核对摘要、文件命名格式 |
| `general` | 其他跨场景通用个人偏好 | 回答长度、先给大纲再展开等 |

---

## 日常四步自动闭环

脚本位于本技能目录的 [habit_evolver.py](scripts/habit_evolver.py)，默认数据目录 `~/.habit-evolver/`（可通过 `--memory-dir` 或 `HABIT_EVOLVER_DIR` 自定义）。

### 1. 开工前自动生成个性化规范指引（Guide / Recall）
在开始制作或修改任何**文档、视频、表格、PPT、产品、网页或其他交付物**前，先运行 `guide`（或 `recall`）让模型自主载入本类产物的硬规矩、偏好与历史避坑禁区，避免重犯老错：

```bash
python3 scripts/habit_evolver.py guide --task "<当前要做的产物与任务>" --top-k 12
```

- 命中的 **`🔴 硬规矩`** 必须无条件执行；
- 命中的 **`🟡 偏好`** 默认优先遵守（若用户当次有相反明确指示，以当次为准）。

### 2. 交稿前自动自检调试（Pre-Delivery Checklist）
输出最终文本或文件前，生成本次任务的个人成品验收单，逐条核对并先修掉不达标处，再交给用户：

```bash
python3 scripts/habit_evolver.py checklist --task "<当前任务名称>"
```

### 3. 改稿时自动嗅探与沉淀（Capture & Auto-Promote）
当用户在修改过程中提出**可复用的通用要求**（而非只针对当前这一句话的临时改动）时：
- **用户明确表态**（“记住 / 以后一律 / 下次不要再……”）：立即抽象为通用规则调用 `add` 入库，并简短回报；
- **用户未显式说记住，但纠正了清晰的格式/结构/内容/排版习惯**：先改好稿件，在答复末尾用 1 行轻问——*“检测到一条可复用工作习惯（xxx），是否记入你的本地习惯库？”*；
- **同类问题被用户重复提醒 ≥2 次**：引擎自动将其升级为 **`🔴 硬规矩`**，下次新对话强约束执行。

```bash
python3 scripts/habit_evolver.py add \
  --domain slides_and_visuals \
  --title "汇报 PPT 每页底部必须给出一句定量核心结论" \
  --rule "制作工作或项目汇报 PPT 时，每一页数据/方案页底部必须用单行醒目结论概括本页核心判断，避免只堆素材无观点。" \
  --check-rule "逐页检查 PPT 是否具备清晰单行结论栏，无大段密集文字堆砌。" \
  --anti-pattern "切忌满页铺满长段落文字却看不出这一页想表达什么结论。" \
  --priority preference
```

### 4. 每日定时自动学习（Daily Sleep Evolution）
详见 [每日自动化配置指南](references/automation-prompt.md)：

```bash
# 通用自适应初始化（默认 auto，也可任选 --preset general / academic-research / business-finance / product-engineering / legal-consulting / content-teaching）
python3 scripts/habit_evolver.py init --preset auto

# 手动挖掘最近 24 小时本机对话中的高频纠错信号（只读扫描 + 自动脱敏 + 生成待确认简报）
python3 scripts/habit_evolver.py mine-daily --lookback-hours 24

# 开启每日 23:30 本地定时学习（macOS launchd / Linux cron / Windows Task Scheduler）
python3 scripts/habit_evolver.py install-schedule --hour 23 --minute 30

# 可选：跨端原生自动触发规则与 Hook 挂载（Antigravity / Cursor .mdc / Claude Code UserPromptSubmit / Codex AGENTS.md）
python3 scripts/habit_evolver.py install-hooks --clients auto

# 可选：语义级习惯精炼（默认 100% 离线本机 Ollama，或 --export-prompt-only 导出脱敏提示词给当前 AI）
python3 scripts/habit_evolver.py semantic-mine --lookback-hours 24 --export-prompt-only
python3 scripts/habit_evolver.py semantic-mine --lookback-hours 24 --model qwen2.5:7b

# 查看状态、采纳确认条目、或随时一键回滚
python3 scripts/habit_evolver.py status
python3 scripts/habit_evolver.py adopt --file ~/.habit-evolver/staging/candidates_YYYY-MM-DD.json --all
python3 scripts/habit_evolver.py rollback
```

## 隐私与安全红线

1. **100% 本地只读**：仅扫描本机历史对话，自动脱敏手机号、银行卡、身份证、邮箱与 API Key，绝不上传任何第三方服务器。
2. **只记方法不记机密**：严禁把具体客户名称、未公开数据或敏感正文写入习惯条文。
3. **变更可回滚、卸载保数据**：每次更新自动留存快照至 `~/.habit-evolver/backups/`，卸载默认保留用户的全部个人沉淀。
