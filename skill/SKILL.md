---
name: habit-evolver
description: >
  Local adaptive work-habit & deliverable-standard self-evolution skill (zero dependencies, 100% private).
  Use when drafting, revising, or formatting reports, financial/real-estate/primary-market analyses,
  academic papers, slides, spreadsheets, or emails so the agent recalls the user's confirmed habits before
  starting, self-checks deliverables before handoff, captures recurring corrections (auto-promoting repeated
  corrections to hard rules), and evolves daily from local sessions.
metadata:
  version: "1.0.0"
---

# Habit-Evolver（本地自适应工作习惯自进化技能）

让你的 AI Agent **真正记住你在不同对话里反复强调的格式、结构、行业口径、语气与成品要求**，并根据你的本地真实工作场景持续进化——**纯 Python 3.10+ 标准库、零第三方依赖、100% 本地隐私安全、兼容 Antigravity / Codex / Claude Code / Cursor / Gemini CLI**。

## 为什么不会越用越乱（核心原则）

1. **按你自己的工作自适应生长**：安装后默认以 `auto` 模式起步，可自动根据你的本地对话识别并解锁适合的业务分区（如金融报告/房产分析/一级市场、学术科研、产品工程），也可随时用 `add-domain` 创建任意职业专属分区，绝不强行套用无关模板。
2. **只存抽象方法，绝不存机密正文**：内置手机号、银行卡、身份证、邮箱与 API Key 脱敏；只沉淀“口径、结构、排版、语气、避坑标准”，绝不把未公开项目标的或机密数据写进习惯库。
3. **防膨胀与可回滚**：相似要求自动去重合并并累加 `repeat_count`，同类纠错重复 ≥2 次自动升级为 `🔴 硬规矩`；每次改动自动保存备份，随时 `rollback` 一键撤回。

---

## 日常四步自动闭环

脚本位于本技能目录的 [habit_evolver.py](scripts/habit_evolver.py)，默认读写用户本地目录 `~/.habit-evolver/`（可用 `--memory-dir` 或环境变量 `HABIT_EVOLVER_DIR` 覆写）。

### 1. 开工前自动召回（Recall）
在开始撰写或修改报告、分析文档、论文、PPT、表格或邮件前，先按任务描述召回相关习惯与硬规矩：

```bash
python3 scripts/habit_evolver.py recall --query "<当前任务与文档类型>" --top-k 10
```

- 命中的 **`🔴 硬规矩`** 必须无条件执行；
- 命中的 **`🟡 偏好`** 默认优先遵守（若用户本次有相反明确指示，以本次指示为准）。

### 2. 交稿前自动自检调试（Pre-Delivery Checklist）
输出最终文本或文件前，拉出匹配本次任务的验收清单，逐条对照自检并先修掉不达标处，再交给用户：

```bash
python3 scripts/habit_evolver.py checklist --task "<当前任务名称>"
```

### 3. 改稿时自动嗅探与沉淀（Capture & Promote）
当用户在修改过程中提出**可复用的要求**（而非只针对当前这一句话的临时修改）时：
- **用户明确表态**（如“记住”“以后一律”“下次不要再……”）：立即调用 `add` 入库，并简短回报已记住哪条习惯；
- **用户未明确说记住，但给出了清晰的通用格式/逻辑/口径纠错**：先改好稿件，在回复末尾用 1 行轻问——*“检测到一条可复用工作习惯（xxx），是否写入你的本地习惯库？”*；
- 若相同要求再次被提醒（累计 ≥2 次），引擎自动将其升级为 **`🔴 硬规矩`**。

```bash
python3 scripts/habit_evolver.py add \
  --domain <分区名> \
  --title "<一句话标题>" \
  --rule "<具体可执行的标准要求>" \
  --check-rule "<交稿前如何核对>" \
  --anti-pattern "<常见错误反例>" \
  --priority preference
```

### 4. 每日定时自动学习（Daily Sleep Evolution）
支持两种互补模式，详见 [每日自动化配置指南](references/automation-prompt.md)：

- **本地离线挖掘 + 定时任务（零 Token 消耗）**：
```bash
# 首次初始化（auto 自动适配，也可指定 --preset finance-primary-market / academic-research / product-engineering）
python3 scripts/habit_evolver.py init --preset auto

# 手动挖掘最近 24 小时本机对话中的高频纠错信号（只读扫描，自动脱敏，写入 staging 待确认）
python3 scripts/habit_evolver.py mine-daily --lookback-hours 24

# 开启每日 23:30 本地定时挖掘（macOS 自动注册 launchd，Linux 自动注册 crontab）
python3 scripts/habit_evolver.py install-schedule --hour 23 --minute 30

# 查看状态与最新学习简报，并按需采纳或一键回滚
python3 scripts/habit_evolver.py status
python3 scripts/habit_evolver.py adopt --file ~/.habit-evolver/staging/candidates_YYYY-MM-DD.json --all
python3 scripts/habit_evolver.py rollback
```
- **AI 语义深度复盘（Antigravity `/automation` 或夜间会话）**：让 Agent 先运行 `mine-daily` 拿到脱敏候选，再结合语义归并精炼、向用户展示次日可读的变更摘要（`~/.habit-evolver/staging/daily_digest_YYYY-MM-DD.md`），不静默删改用户手写的核心规则。

## 安全与边界红线

1. 每日日志扫描**严格只读**，不修改任何历史对话文件；不上传任何本地日志或习惯库至外部服务器。
2. 遇到一次性、强绑定具体项目实体名称或临时数字的要求，**不要**写入全局习惯库。
3. 卸载工具默认保留 `~/.habit-evolver/` 下的个人沉淀成果，绝不私自删除用户的记忆文件。
