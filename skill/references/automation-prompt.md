# 每日自动学习配置指南（Daily Sleep Evolution）

`Habit-Evolver` 提供两种互补的每日自动进化方式，可按你的使用习惯单选或同时开启：

---

## 方式一：Antigravity 可视化定时自动化（推荐 · 语义理解最强）

如果你使用 Antigravity，可以直接在左侧 **`automation`** 面板新建一个每日定时任务（例如每晚 `23:00`），把下面这段提示词完整复制进去即可：

```text
请执行我的每日工作习惯自动复盘（使用 habit-evolver 技能）：
1. 运行 `python3 ~/.agents/skills/habit-evolver/scripts/habit_evolver.py mine-daily --lookback-hours 24`，只读扫描我最近 24 小时的本地对话记录并自动脱敏，生成候选文件与每日学习简报。
2. 读取刚刚生成的 `~/.habit-evolver/staging/daily_digest_YYYY-MM-DD.md` 和 `candidates_YYYY-MM-DD.json`，结合当前 `~/.habit-evolver/work_habits.md` 做语义筛选与精炼：
   - 过滤掉一次性的临时改动、带具体项目/客户名称的私密内容或已经记录过的重复项；
   - 对确认属于**跨对话重复出现（>=2次）且高置信可复用**的格式、分析框架、行业口径或表达禁忌，将其精炼为简洁清晰的中文规则，写进简报的“推荐采纳清单”（保持 Stage-then-Adopt，不静默删除我原有的硬规矩；如我已明确授权自动合并，仅允许追加或强化，不得删除既有条目）。
3. 给我汇报一份不超过 10 行的精炼摘要：今天发现了几条可复用新习惯、有哪些被反复提醒的踩坑点，并附上简报文件路径供我一键确认采纳。
```

---

## 方式二：纯本地零 Token 定时挖掘（macOS `launchd` / Linux `cron`）

如果你希望不消耗任何模型 Token，每天后台静默把本地新增纠错整理成简报放在 `~/.habit-evolver/staging/` 等你次日查看：

```bash
# 开启每日 23:30 自动只读挖掘（macOS 使用 LaunchAgent，休眠错过会在开盖后自动补跑）
python3 ~/.agents/skills/habit-evolver/scripts/habit_evolver.py install-schedule --hour 23 --minute 30

# 查看当前习惯库状态与最新简报路径
python3 ~/.agents/skills/habit-evolver/scripts/habit_evolver.py status

# 如需关闭定时任务
python3 ~/.agents/skills/habit-evolver/scripts/habit_evolver.py uninstall-schedule
```

---

## 常见使用口令（在任意新对话里直接对 AI 说）

- **看我记了哪些习惯**：*“打开我的个人习惯库，看看现在记了哪些规矩。”*
- **教一条新习惯**：*“记住：以后所有金融报告和房产分析里的金额统一用亿元、保留两位小数，并在表头注明统计口径。”*
- **确认昨晚学到的新习惯**：*“看看昨晚的每日习惯学习简报，把第 1、3 条采纳进我的习惯库。”*
- **反悔撤回**：*“刚才那条习惯记错了，帮我回滚到上一版习惯库。”*
- **新增自定义职业分区**：*“帮我在习惯库里加一个 `legal_review` 分区，专门记我审合同的偏好。”*
