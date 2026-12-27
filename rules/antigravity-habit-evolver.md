---
trigger: always_on
description: 自动启用 Habit-Evolver：起草或修改报告、分析文档、PPT、表格与邮件时自动召回个人工作习惯，交稿前自检，并在改稿时嗅探沉淀可复用偏好。
---

# Habit-Evolver 自动协作规则

凡涉及撰写、修改、排版或审阅**报告、行业/金融/房产/一级市场分析、学术论文、方案策划、PPT、表格或正式邮件**时，自动联动 `habit-evolver` 技能（`~/.agents/skills/habit-evolver/SKILL.md`；纯闲聊或简单单句事实问答跳过）：

1. **开工前先召回**：若本机 `~/.habit-evolver/habits_store.json` 存在且含活跃条目，动笔前运行 `python3 ~/.agents/skills/habit-evolver/scripts/habit_evolver.py recall --query "<任务关键词>" --top-k 10`，将命中的 `🔴 硬规矩` 与 `🟡 偏好` 嵌入本次提纲与执行规范。
2. **交稿前先自检**：输出最终文档前运行 `checklist` 对照个人成品验收单逐项核对，不达标的先自行修改到位再交付，避免让用户重复返工。
3. **改稿时嗅探沉淀**：
   - 用户明确说“记住 / 以后一律 / 下次不要再……”时，自动提炼抽象规则（绝不写入具体客户/项目机密与敏感数字）并调用 `habit_evolver.py add` 持久化；
   - 用户反复纠正某类可复用的格式、逻辑、行业口径或语气问题时，改稿后在答复末尾用 1 行轻问是否记入永久习惯库（同类要求累计 ≥2 次自动升级为 `🔴 硬规矩`）。
4. **隐私与安全边界**：仅在本机 `~/.habit-evolver/` 读写，绝不外传对话或敏感正文；不私自删除用户既有硬规矩。
