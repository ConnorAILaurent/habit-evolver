<!-- habit-evolver:start -->
## Habit-Evolver（本地个性化工作习惯自进化规则）

制作或修改文档、报告、PPT、表格、视频、产品原型、网页或代码交付物时（纯闲聊跳过）：
1. 若本机 `~/.habit-evolver/habits_store.json` 存在且含活跃条目，开工前先运行 `python3 ~/.agents/skills/habit-evolver/scripts/habit_evolver.py guide --task "<任务描述>"`，严格遵守命中的 `🔴 硬规矩` 与 `🟡 偏好`，规避 `🚫 历史踩坑禁区`。
2. 交稿前运行 `checklist --task "<任务描述>"` 自检不达标项并先行修好。
3. 用户明确提出“记住 / 以后一律 / 下次不要再……”时，抽象为无敏感数据的通用规则调用 `habit_evolver.py add` 持久化；同类纠错 ≥2 次自动升硬规矩。
<!-- habit-evolver:end -->
