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
  <b>中文</b> · <a href="README_EN.md">English</a> · <a href="presets/QUICKSTART_FINANCE.md">金融/房产/一级市场指南</a> · <a href="skill/references/automation-prompt.md">每日自动学习配置</a>
</p>

---

## 一句话介绍

**Habit-Evolver** 是一个**零依赖、100% 本地运行、跨 AI 端通用的个人工作习惯与成品偏好自进化 Skill**。

它把你在不同对话里反复强调的**格式排版、分析框架、行业口径、行文语气与避坑红线**，自动沉淀到你本机的 `~/.habit-evolver/` 记忆库中；安装后会根据你的真实工作内容**自适应生长出专属业务分区**，并在每一次新对话里做到：**开工前自动召回 → 交稿前自动自检 → 改稿时自动嗅探升级 → 每晚定时静默复盘进化**。

> 适用于 **Antigravity、Codex、Claude Code、Cursor、Gemini CLI、Windsurf** —— 一套脚本全端同步，无需管理员权限，不装任何第三方 Python 包。

---

## 为什么做 Habit-Evolver？（直击日常用 AI 的真实痛点）

| 痛点场景 | 使用前（传统对话模式） | 使用 Habit-Evolver 后 |
|---|---|---|
| **换个新对话就失忆** | 上个对话刚强调完「表格金额统一亿元保留两位小数」「报告首页必须结论先行」，新开对话 AI 又全部忘光 | 开工前自动跑 `recall`（中英文 BM25 + 场景路由），精准加载对应硬规矩，**开局即对齐** |
| **反复人工挑刺返工** | 写金融报告、房产分析、一级市场尽调或科研论文时，每轮都要人工重复检查同一批低级口径与排版毛病 | 交稿前自动拉取 `checklist` 个人成品验收单，AI **先自己逐条核对修好**再交付 |
| **提醒多遍还是再犯** | 随口提的纠错埋在旧聊天记录里，没有优先级与沉淀机制 | 改稿时自动嗅探可复用要求、相似规则智能合并防膨胀；**同类纠错累计 ≥2 次自动升级为 `🔴 硬规矩`** |
| **规则越堆越乱 / 怕改坏** | 把几百条要求全塞进系统提示词，既挤占上下文，又容易把一次性改动错写死 | 分领域按需召回 + 每日挖掘落盘 `staging` 简报待确认 + **每次变更自动备份，随时 `rollback` 一键回滚** |
| **担心机密报告泄密** | 不敢用第三方云端记忆插件，怕未公开的项目标的数据、财务原表或论文手稿外泄 | **100% 纯本地运行**，只读扫描本机日志，自动脱敏手机号/银行卡/身份证/邮箱/API Key，只存抽象方法与口径 |

---

## 核心工作原理：四步自适应进化闭环

<p align="center">
  <img src="assets/loop-diagram.svg" alt="Habit-Evolver Closed-Loop Architecture" width="100%" />
</p>

### 1. 安装后按你自己的工作自适应进化（Adaptive Domain Taxonomy）
不需要人人套用同一份死板模板。`Habit-Evolver` 内置四组通用底座分区（`format_deliverable` 成品排版、`structure_and_logic` 内容逻辑、`tone_and_taboos` 语气禁忌、`general` 通用协作），并支持三种进化模式：
- **`--preset auto`（默认推荐）**：首次安装和每日复盘时，只读扫描本机近期对话，**自动识别并解锁**匹配你职业方向的业务分区；
- **开箱行业预设**：
  - `finance-primary-market`：自动配备 **金融报告 (`financial_report`)**、**房产/不动产分析 (`real_estate`)**、**金融一级市场 PE/VC/并购/尽调 (`primary_market`)** 三大专精分区；
  - `academic-research`：配备 **学术论文与审稿返修 (`academic_paper`)**、**科研代码与可复现实验 (`experiment_code`)** 分区；
  - `product-engineering`：配备 **产品方案 (`product_spec`)**、**软件工程 (`software_engineering`)** 分区；
- **任意职业自由扩展**：随时运行 `add-domain` 增加你的专属分区（如 `legal_contracts` 法律合同、`consulting_deck` 咨询报告、`ecommerce_ops` 运营投放）。

### 2. 中英文 BM25 智能召回 + 硬规矩优先（防上下文膨胀）
本地引擎对中文字、中文二元词组（bigram）与英文词元联合建立轻量 BM25 检索，并叠加“当前任务领域命中 + `🔴 硬规矩` 权重加权”。哪怕你日后沉淀了上百条工作习惯，每次写不同文档时也只精准加载最相关的 Top-K 条目，既不漏硬规矩，又不浪费 Token。

### 3. 反膨胀自动合并与“两次重复升级硬规矩”
当新提炼的习惯与同分区既有条目语义相似度达标（忽略脱敏占位符干扰），引擎不会制造冗余重复条，而是**就地合并、刷新表述并累加 `repeat_count`**。一旦某类纠错被你重复提醒 **≥2 次**，自动晋升为最高优先级 **`🔴 硬规矩`**，并在交稿自检清单中标记为 `【必检硬规矩】`。

### 4. 每日定时自动学习（双轨模式：零消耗离线挖掘 + AI 深度语义复盘）
- **本地离线定时挖掘（零 Token 消耗）**：通过 `install-schedule --hour 23 --minute 30` 注册 **macOS LaunchAgent（`launchd`，电脑夜间休眠错过也会在次日开盖自动补跑）** 或 **Linux `crontab`**，只读扫描最近 24 小时本机新增的 **Antigravity / Codex / Claude Code** 对话日志，自动脱敏并输出 `~/.habit-evolver/staging/daily_digest_YYYY-MM-DD.md` 待你审阅采纳。
- **AI 可视化深度复盘（语义理解更强）**：附带开箱即用的 [Antigravity `/automation` 提示词模板](skill/references/automation-prompt.md)，可每晚让 AI 结合上下文把你当天对复杂金融估值、房产现金流或论文论证的隐性偏好精炼成高质量规矩。

---

## 一分钟快速安装

### 方式 A：直接交给你的 AI Agent 安装（零命令行上手，最推荐）

把本仓库下载（或直接从 [Releases](https://github.com/ConnorAILaurent/habit-evolver/releases) 下载压缩包解压）后，发给你的 **Antigravity / Codex / Claude Code**，直接复制下面一句话：

- **通用自适应安装**：
  > “帮我运行这个文件夹里的 `./install.sh --preset auto --with-rule --schedule 23:30` 安装 Habit-Evolver，并按 `skill/references/automation-prompt.md` 帮我开启每日自动学习。”
- **金融报告 / 房产分析 / 金融一级市场从业者专享**：
  > “帮我运行这个文件夹里的 `./install.sh --preset finance-primary-market --with-rule --schedule 23:30` 安装 Habit-Evolver，并按 `skill/references/automation-prompt.md` 帮我开启每晚自动学习工作习惯。”

### 方式 B：终端一键安装（macOS / Linux）

```bash
git clone https://github.com/ConnorAILaurent/habit-evolver.git
cd habit-evolver

# 1) 通用自适应安装 + 安装 Antigravity 常驻自动触发规则 + 开启每晚 23:30 自动学习
./install.sh --preset auto --with-rule --schedule 23:30

# 2) 指定行业预设安装（可选：finance-primary-market / academic-research / product-engineering / general）
./install.sh --preset finance-primary-market --with-rule --schedule 23:30
```

> **提示**：加上 `--with-rule` 后会在 `~/.gemini/config/rules/habit-evolver.md` 安装 Antigravity 常驻规则——此后每开一个新对话写报告、分析或 PPT，AI 都会在后台自动调用，无需你每次手动提醒。

---

## 真实工作场景演练（金融 · 房产 · 一级市场示例）

1. **教它你的第一条核心口径**（在任意对话里直接语音/打字对 AI 说，或命令行执行）：
   ```bash
   CLI="$HOME/.agents/skills/habit-evolver/scripts/habit_evolver.py"

   python3 "$CLI" add \
     --domain primary_market \
     --title "一级市场投决与尽调报告首页必须结论先行" \
     --rule "一级市场项目分析与尽调报告第一页须先给出明确投资结论、核心估值区间与 Top-3 可核查风险，再展开行业与财务拆解。" \
     --check-rule "确认首页包含明确结论、估值区间和三大核心风险，没有先堆砌冗长宏观背景。" \
     --anti-pattern "切忌前两页全是泛泛的宏观行业综述，翻到后面才看到核心判断。" \
     --priority hard \
     --tags 一级市场 尽调 投决 结论先行

   python3 "$CLI" add \
     --domain financial_report \
     --title "表格金额统一换算为亿元并保留两位小数" \
     --rule "金融与房产分析表格中的金额统一用亿元、保留两位小数，并在表头注明口径与统计周期。" \
     --priority hard \
     --tags 亿元 小数位 表格 房产
   ```
2. **几天后新开一个完全空白的对话**：*“帮我写一份华东商业地产一级市场项目的尽调摘要”*
   - AI 开工前自动执行 `recall --query "华东商业地产 一级市场 项目尽调摘要"` → 立刻召回上述两条 `🔴 硬规矩`；
   - AI 交稿前自动执行 `checklist --task "商业地产一级市场项目尽调摘要"` → 自动生成并逐条勾选：
     ```markdown
     # 交稿前个人成品自检清单（任务：商业地产一级市场项目尽调摘要）

     - [ ] 【必检硬规矩】 **一级市场投决与尽调报告首页必须结论先行**（`HB-001`）：确认首页包含明确结论、估值区间和三大核心风险，没有先堆砌冗长宏观背景。
       - 避坑核查：切忌前两页全是泛泛的宏观行业综述，翻到后面才看到核心判断。
     - [ ] 【必检硬规矩】 **表格金额统一换算为亿元并保留两位小数**（`HB-002`）：确认成品严格满足：表格金额统一换算为亿元并保留两位小数
     ```
3. **随时打开 `~/.habit-evolver/work_habits.md`**：所有沉淀下来的个人工作标准以清晰 Markdown 呈现，透明可控，一眼看懂 AI 记住了什么。

---

## 隐私与安全架构（金融投研与未发表论文放心用）

| 防护层 | 具体工程保障 |
|---|---|
| **零外发本地架构** | 纯 Python 3.10+ 标准库，无任何网络请求、无遥测、无云端数据库；所有数据仅存在于你的 `~/.habit-evolver/` |
| **敏感信息自动脱敏** | 挖掘与入库前自动拦截并替换为占位符：API Key（`sk-`/`AIza`/`ghp_`/`xox*`）、JWT/Bearer Token、私钥头、11 位手机号、16–19 位银行卡号、18 位身份证号、电子邮箱 |
| **只读扫描不改原记录** | `mine-daily` 仅以只读方式解析本机 Antigravity / Codex / Claude Code 的 JSONL 日志，绝不篡改任何对话历史 |
| **Stage-then-Adopt 与秒级回滚** | 每日挖掘结果先写入 `staging/daily_digest_YYYY-MM-DD.md`，绝不静默覆盖你手写的核心规矩；每次修改前自动备份到 `backups/`（保留最近 25 份），随时 `rollback` 一键还原 |
| **卸载保数据** | 运行 `./uninstall.sh` 默认只移除技能与定时任务，**完整保留 `~/.habit-evolver/` 中的个人习惯资产**（仅显式加 `--purge-data` 才清除） |

---

## 多端兼容矩阵

| AI 客户端 | 自动安装路径 | 支持方式 |
|---|---|---|
| **Antigravity** | `~/.gemini/config/skills/habit-evolver` + `~/.gemini/config/rules/habit-evolver.md` | 标准 `SKILL.md` + `always_on` 自动触发规则 + 原生 `automation` |
| **OpenAI Codex** | `~/.agents/skills/habit-evolver` | 标准 `SKILL.md`（权威源目录） |
| **Claude Code** | `~/.claude/skills/habit-evolver` | 自动软链同源 + 日志自动识别 |
| **Cursor** | `~/.cursor/skills/habit-evolver` | 自动软链同源 |
| **Gemini CLI** | `~/.gemini/skills/habit-evolver` | 自动软链同源 |
| **Windsurf** | `~/.codeium/windsurf/skills/habit-evolver` | 自动软链同源 |

---

<details>
<summary><b>📖 展开查看完整 CLI 命令参考与目录结构</b></summary>

### 完整命令行参考

```bash
CLI="$HOME/.agents/skills/habit-evolver/scripts/habit_evolver.py"

# 初始化 / 切换预设
python3 "$CLI" init --preset auto
python3 "$CLI" init --preset finance-primary-market

# 查看当前分区、活跃习惯数与最新每日学习简报
python3 "$CLI" status

# 新增自定义职业分区
python3 "$CLI" add-domain --key legal_contracts --title "法律合同审阅" --keywords 合同 违约金 赔偿 条款

# 新增或强化一条习惯（相似要求自动合并，重复 >=2 次自动升 hard）
python3 "$CLI" add --domain format_deliverable --title "..." --rule "..." --check-rule "..." --anti-pattern "..." --priority preference

# 开工前按任务召回相关习惯
python3 "$CLI" recall --query "财务估值报告 PPT排版" --top-k 10

# 交稿前生成个人成品自检清单
python3 "$CLI" checklist --task "季度不动产市场分析报告"

# 手动挖掘最近 N 小时本机对话，生成脱敏学习简报
python3 "$CLI" mine-daily --lookback-hours 24

# 采纳全部或指定编号的候选习惯
python3 "$CLI" adopt --file ~/.habit-evolver/staging/candidates_YYYY-MM-DD.json --all
python3 "$CLI" adopt --file ~/.habit-evolver/staging/candidates_YYYY-MM-DD.json --ids CAND-001 CAND-002

# 一键回滚到上一次修改前的快照
python3 "$CLI" rollback

# 安装 / 卸载每日定时本地挖掘（macOS launchd / Linux cron）
python3 "$CLI" install-schedule --hour 23 --minute 30
python3 "$CLI" uninstall-schedule
```

### 仓库目录结构

```text
habit-evolver/
├── assets/
│   ├── banner.svg                      # 高清矢量项目 Banner
│   └── loop-diagram.svg                # 四步自适应进化闭环架构图
├── install.sh                          # 跨端一键安装脚本（零 sudo）
├── uninstall.sh                        # 安全卸载脚本（默认保留用户习惯数据）
├── skill/
│   ├── SKILL.md                        # 标准跨端 Agent Skill 说明书
│   ├── scripts/habit_evolver.py        # 核心自适应引擎（纯 Python 3.10+ 标准库）
│   └── references/automation-prompt.md # Antigravity 每日定时复盘提示词模板
├── rules/
│   └── antigravity-habit-evolver.md    # 可选 Antigravity always_on 自动触发规则
├── presets/
│   ├── QUICKSTART_FINANCE.md           # 金融报告 / 房产分析 / 一级市场一页速查指南
│   ├── finance-primary-market.json     # 金融·房产·一级市场领域关键词预设
│   └── academic-research.json          # 学术论文与科研实验领域关键词预设
├── tests/
│   └── test_habit_evolver.py           # 全路径自动化单元测试
└── .github/workflows/ci.yml            # GitHub Actions 跨版本 Python CI（3.10 / 3.12 / 3.14）
```

</details>

---

## 本地测试与贡献

```bash
python3 -m unittest discover -s tests -v
```

欢迎提交 PR 分享更多行业分区预设（如法律、医疗、咨询、设计、运营）或改进中文/英文纠错信号识别规则！本项目采用 [MIT License](LICENSE) 开源。
