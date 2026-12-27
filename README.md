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
  <b>中文</b> · <a href="README_EN.md">English</a> · <a href="https://connorailaurent.github.io/habit-evolver/">交互体验主页</a> · <a href="presets/README.md">全行业可选预设</a> · <a href="skill/references/automation-prompt.md">每日自动学习配置</a>
</p>

---

## 一句话介绍

**Habit-Evolver** 是一个**面向所有领域的通用个性化经验学习 Agent Skill**（零第三方依赖、100% 本地隐私安全）。

无论你是制作或修改**文档、报告、PPT、表格、视频、产品原型、网页、代码还是其他任何文件**，每个人对成品都有自己独特的审美、口径、结构与避坑要求。`Habit-Evolver` 会把你在不同对话里反复强调过的习惯和个性化特征自动沉淀到本机 `~/.habit-evolver/`，随你的真实工作场景**自适应进化**，并在下一次动手时**自主生成规范指引，防止大模型重犯老错**：

> **开工前自动生成个人规范指引（`guide`）→ 交稿前逐项自检（`checklist`）→ 改稿时沉淀并自动升级硬规矩（`add`）→ 每晚定时静默复盘进化（`mine-daily`）**。

兼容 **Antigravity、OpenAI Codex、Claude Code、Cursor、Gemini CLI、Windsurf** —— 一套脚本全端同步，无需管理员权限，不装任何 Python 第三方库。

---

## 为什么每个人都会遇到这个痛点？

| 常见痛点 | 使用前（传统 AI 对话） | 使用 Habit-Evolver 后 |
|---|---|---|
| **换个新对话就失忆** | 上个对话明明强调过「PPT 每页底部加一句核心结论」「Word 统一字体与标题层级」「表格数字保留两位小数」，新开对话 AI 又全部忘光 | 开工前自动跑 `recall`（中英文 BM25 + 场景路由），精准加载你该类任务的硬规矩，**开局即对齐** |
| **交稿前反复人工挑刺** | 每次改文档、调 PPT、核表格都要像带实习生一样，反复重复说同一批格式和逻辑要求 | 交稿前自动拉取 `checklist` 个人成品验收单，AI **先自己逐条核对返修**再交给你 |
| **说了很多遍还是犯错** | 零散纠错沉在历史聊天里，没有沉淀也没有优先级 | 改稿时自动嗅探可复用要求、相似规则自动合并防膨胀；**同类纠错累计 ≥2 次自动升级为 `🔴 硬规矩`** |
| **行业千差万别，模板死板** | 固定写死的模板不贴合个人真实工作，反而处处掣肘 | 开箱内置 **文档 / PPT / 表格 / 语气 / 文件工作流** 六大通用底座，支持 `auto` 自动解锁行业分区与 `add-domain` 无限自定义 |
| **担心工作文件泄密** | 不敢把未公开文档、客户材料或手稿交给第三方云端记忆插件 | **100% 纯本地运行**，只读扫描本机日志，自动脱敏手机号/银行卡/身份证/邮箱/API Key，只存抽象方法与标准 |

---

## 四步自适应进化闭环

<p align="center">
  <img src="assets/loop-diagram.svg" alt="Habit-Evolver Closed-Loop Architecture" width="100%" />
</p>

### 1. 通用九大产物底座 + 任意行业自由生长
无需配置即可直接覆盖每个人做任何文件/产物时的个性化经验：
- **`documents_and_reports`**（文档与报告：Word / PDF / Markdown / 方案 / 周报 / 纪要的结论结构与排版规范）
- **`slides_and_visuals`**（PPT 汇报与图文视觉：页数节奏、每页底部结论条、封面海报、字体与配色审美）
- **`spreadsheets_and_data`**（表格与数据交付：Excel / CSV 单位、小数位、口径标注与核对标准）
- **`video_and_media`**（视频、动效与音频：画幅比例、字幕安全区、节奏转场、封面与音效习惯）
- **`product_and_web`**（产品、网页与交互体验：PRD 规范、界面留白层级、交互细节与响应式验收）
- **`code_and_engineering`**（代码与工程交付：目录归类、工程注释、测试与可复现规范）
- **`tone_and_taboos`**（表达语气、用词习惯与绝对禁忌：克制专业、拒绝“AI味”与套话）
- **`workflow_and_files`**（个人工作流与文件管理：命名规则、单一权威版本原地修改、交稿必附摘要）
- **`general`**（其他跨场景个人通用经验）

在此之上，`--preset auto` 会根据你的本地工作内容自动解锁垂直行业分区，也随时可用 `add-domain` 创建任意职业专属分区（详见 [全行业预设表](presets/README.md)）。

### 2. 中英文 BM25 精准召回（永不挤爆上下文）
本地引擎对中文字、中文二元词组（bigram）与英文词元联合建立轻量 BM25 检索，叠加当前场景与 `🔴 硬规矩` 权重。即便你长期沉淀了上百条个人经验，每次开工也只精准调出当前任务最相关的条目。

### 3. 反膨胀智能合并 + 两次重复自动升硬规矩
当新捕获的要求与同分区既有习惯语义高度相似时，引擎自动合并更新并累加 `repeat_count`，绝不越积越乱；只要同类毛病被你重复纠正 **≥2 次**，自动晋升为 **`🔴 硬规矩`**，后续在自检清单中强制标记为 `【必检硬规矩】`。

### 4. 每日定时自动学习（本地静默挖掘 + 可选 AI 深度复盘）
- **零 Token 本地定时挖掘**：`install-schedule --hour 23 --minute 30` 自动注册 **macOS LaunchAgent（`launchd`，电脑夜间休眠错过也会在次日开盖自动补跑）** 或 **Linux `crontab`**，只读扫描最近 24h 本机 Antigravity / Codex / Claude Code 对话日志，自动脱敏并生成 `~/.habit-evolver/staging/daily_digest_YYYY-MM-DD.md` 待你审阅采纳。
- **AI 语义深度复盘**：附带开箱即用的 [Antigravity `/automation` 提示词模板](skill/references/automation-prompt.md)，让 AI 每晚结合完整语义精炼你的新习惯，并保留历史快照支持随时 `rollback`。

---

## 全行业适用场景示例

| 职业 / 场景 | 你平时反复提的典型个人要求（自动沉淀后下次全自动遵守） |
|---|---|
| **通用职场 / 文档 PPT 表格** | PPT 每页底部必配单行核心结论；文档首页先给执行摘要；表格数值统一单位并固定保留两位小数 |
| **视频 / 动效 / 内容创作** | 竖屏视频默认特定画幅与字幕安全区；口播禁用生硬翻译腔；导出前自动核对封面与音画同步 |
| **产品 / 网页 / 软件工程** | 网页界面拒绝花哨廉价卡片与渐变阴影；PRD 先写痛点与指标再画交互；不堆 `_final`/`_v2` 废副本 |
| **科研 / 高校师生** | 论文避免工程黑话与流水账；图表数据必须回溯原始文件；导出文档自动检查引用与排版 |
| **金融 / 房产 / 投研** | 金额统一单位并保留两位小数；报告开篇先给结论与核心风险提示；标明数据来源与统计口径 |
| **法务 / 管理咨询 / 教学** | 合同审阅按风险标红并附替代条款；咨询汇报按 MECE 结构展开；课件每节配案例与思考题 |

---

## 一分钟快速安装（所有人通用）

### 方式 A：直接交给你的 AI Agent 自动安装（零命令行，最简单）

下载本仓库（或从 [Releases](https://github.com/ConnorAILaurent/habit-evolver/releases) 下载最新 `.zip` 解压），把 `habit-evolver` 文件夹发给你的 **Antigravity / Codex / Claude Code**，直接复制这句话：

> **“帮我运行这个文件夹里的 `./install.sh --preset auto --with-rule --schedule 23:30` 安装 Habit-Evolver，并按 `skill/references/automation-prompt.md` 帮我开启每晚自动学习工作习惯。”**

### 方式 B：终端一键安装（macOS / Linux）

```bash
git clone https://github.com/ConnorAILaurent/habit-evolver.git
cd habit-evolver

# 通用自适应安装（推荐所有人）+ 安装 Antigravity 自动触发规则 + 开启每晚 23:30 本地学习
./install.sh --preset auto --with-rule --schedule 23:30
```

> 若想手动指定某行业预设，可把 `--preset auto` 换成 `general`、`academic-research`、`business-finance`、`product-engineering`、`legal-consulting` 或 `content-teaching`。

---

## 真实使用体验（30 秒看懂效果）

1. **平时随口教它几条习惯**（对话里直接说“记住：……”，或用 CLI 写入）：
   ```bash
   CLI="$HOME/.agents/skills/habit-evolver/scripts/habit_evolver.py"

   python3 "$CLI" add \
     --domain slides_and_visuals \
     --title "汇报 PPT 每页底部必须给出一句核心结论" \
     --rule "制作项目或工作汇报 PPT 时，每页底部须有醒目单行结论条概括本页观点，严禁整页堆砌长段文字。" \
     --check-rule "逐页检查是否配有单行核心结论栏，单页无大段密集文字。" \
     --priority hard

   python3 "$CLI" add \
     --domain documents_and_reports \
     --title "所有正式报告首页必须结论先行并附关键风险" \
     --rule "正式文档与分析报告开篇第一页先给核心结论、关键依据和主要风险，再分章节展开论证。" \
     --priority hard

   python3 "$CLI" add \
     --domain spreadsheets_and_data \
     --title "表格数值统一单位并固定保留两位小数" \
     --rule "所有 Excel/Markdown 数据表格中的数值须统一计量单位、保留两位小数，并在表头写清统计口径。" \
     --priority hard
   ```
2. **之后任何一天新开一个空白对话**：*“帮我整理一份季度总结文档并配一版汇报 PPT”*
   - AI 开工前自动执行 `recall` 载入你的三条硬规矩；
   - AI 交稿前自动跑 `checklist` 逐条打勾核验，不达标的先自行改完再交付给你；
   - 你随时可以打开本机 `~/.habit-evolver/work_habits.md` 像看普通笔记一样查阅、增删或 `rollback` 回滚。

---

## 隐私与安全架构

| 防护层 | 工程保障 |
|---|---|
| **零外发纯本地** | 纯 Python 3.10+ 标准库，无任何网络请求与遥测，所有数据仅存在你的本机 `~/.habit-evolver/` |
| **敏感信息自动脱敏** | 挖掘与入库前自动替换：API Key（`sk-`/`AIza`/`ghp_`/`xox*`）、JWT/Bearer Token、私钥头、手机号、银行卡号、身份证号、邮箱 |
| **只读扫描零篡改** | `mine-daily` 仅只读解析本机 Antigravity / Codex / Claude Code 日志，绝不修改任何原记录 |
| **确认后入库 + 一键回滚** | 每日学习简报先落盘 `staging/`，每次修改自动备份到 `backups/`（保留最近 25 份），随时 `rollback` 还原 |
| **卸载保留个人资产** | `./uninstall.sh` 默认保留 `~/.habit-evolver/` 中的全部习惯数据（仅显式传 `--purge-data` 时删除） |

---

## 多端兼容矩阵

| AI 客户端 | 自动安装与链接位置 | 支持方式 |
|---|---|---|
| **Antigravity** | `~/.gemini/config/skills/habit-evolver` + `~/.gemini/config/rules/habit-evolver.md` | 标准 `SKILL.md` + `always_on` 自动触发规则 + 原生 `automation` |
| **OpenAI Codex** | `~/.agents/skills/habit-evolver` | 标准 `SKILL.md`（权威源目录） |
| **Claude Code** | `~/.claude/skills/habit-evolver` | 自动软链同源 + 日志自动挖掘 |
| **Cursor** | `~/.cursor/skills/habit-evolver` | 自动软链同源 |
| **Gemini CLI** | `~/.gemini/skills/habit-evolver` | 自动软链同源 |
| **Windsurf** | `~/.codeium/windsurf/skills/habit-evolver` | 自动软链同源 |

---

<details>
<summary><b>📖 展开查看完整 CLI 命令速查与项目结构</b></summary>

### 常用命令速查

```bash
CLI="$HOME/.agents/skills/habit-evolver/scripts/habit_evolver.py"

python3 "$CLI" init --preset auto                                        # 自适应初始化
python3 "$CLI" status                                                    # 查看分区、习惯数与最新简报
python3 "$CLI" add-domain --key design --title "视觉设计规范" --keywords 配色 留白 字体
python3 "$CLI" add --domain documents_and_reports --title "..." --rule "..." --priority preference
python3 "$CLI" guide --task "写年度总结文档和汇报PPT" --top-k 12          # 开工前生成个人规范指引块
python3 "$CLI" recall --query "写年度总结文档和汇报PPT" --top-k 10          # 开工前原始 JSON 召回
python3 "$CLI" checklist --task "年度总结文档与汇报PPT"                     # 交稿前自检清单
python3 "$CLI" mine-daily --lookback-hours 24                            # 手动挖掘最近 24h 对话
python3 "$CLI" adopt --file ~/.habit-evolver/staging/candidates_YYYY-MM-DD.json --all
python3 "$CLI" rollback                                                  # 一键回滚上一版快照
python3 "$CLI" install-schedule --hour 23 --minute 30                    # 开启每日定时学习
python3 "$CLI" uninstall-schedule                                        # 关闭定时任务
```

### 目录结构

```text
habit-evolver/
├── assets/
│   ├── banner.svg                      # 通用版高清矢量 Banner
│   └── loop-diagram.svg                # 四步自适应进化闭环图
├── install.sh                          # 跨端一键安装脚本（零 sudo）
├── uninstall.sh                        # 安全卸载脚本（默认保留用户数据）
├── skill/
│   ├── SKILL.md                        # 标准跨端 Agent Skill 说明书
│   ├── scripts/habit_evolver.py        # 核心自适应引擎（纯 Python 标准库）
│   └── references/automation-prompt.md # Antigravity 每日定时复盘模板
├── rules/
│   └── antigravity-habit-evolver.md    # 可选 Antigravity always_on 自动规则
├── presets/                            # 多行业平等可选预设（仅分区名与关键词）
├── tests/test_habit_evolver.py         # 自动化单元测试
└── .github/workflows/ci.yml            # GitHub Actions 跨版本 CI
```

</details>

---

## 测试与开源协议

```bash
python3 -m unittest discover -s tests -v
```

欢迎提交 PR 分享更多通用场景优化或行业分区预设！本项目基于 [MIT License](LICENSE) 开源。
