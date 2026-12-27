# 多行业可选预设说明（Optional Domain Presets）

`Habit-Evolver` 本身是**全领域通用的个人经验学习 Agent**：即使不选任何预设，开箱即内置 **文档与报告（`documents_and_reports`）、PPT 汇报与图表（`slides_and_visuals`）、表格与数据（`spreadsheets_and_data`）、语气与禁忌（`tone_and_taboos`）、文件与工作流（`workflow_and_files`）、通用经验（`general`）** 六大底座分区。

如果你希望在通用底座之上，提前解锁某个垂直行业的专属子分区，可在安装或初始化时任选以下预设（均只含分区名称与识别关键词，**不含任何写死的个人规矩**，所有习惯都完全由你自己的本地工作进化而来）：

| 预设名 | 适用人群 | 额外解锁的专属分区 |
|---|---|---|
| `auto`（**默认推荐**） | **所有人** | 自动从你本机近期对话识别并解锁最贴合的分区 |
| `general` | 通用办公 / 全岗位 | 仅保留六大通用底座，后续随需自由生长 |
| `academic-research` | 高校师生、研究员 | 学术论文与审稿返修、科研代码与数据可复现 |
| `business-finance`（兼容别名 `finance-primary-market`） | 金融、房产、投研、一级市场 | 金融与行业研究、房产与不动产分析、一级市场与并购尽调 |
| `product-engineering` | 产品经理、研发工程师 | 产品方案与 PRD、软件工程与代码规范 |
| `legal-consulting` | 法务、合规、管理咨询 | 法务合同与合规审阅、管理咨询与客户交付 |
| `content-teaching` | 自媒体、运营、教师 | 内容创作与新媒体表达、教学讲义与课程材料 |

## 随时自定义任何职业分区

```bash
CLI="$HOME/.agents/skills/habit-evolver/scripts/habit_evolver.py"
python3 "$CLI" add-domain --key design_review --title "设计评审与视觉规范" --keywords 视觉 留白 动效 交互 figma
```
