# 🤖 AI 编程 · 沐宸AI

[沐宸AI 技术网站](https://www.mcai-labs.com/) · [AI 编程实战专栏](https://www.mcai-labs.com/ai-coding/)

一个需求交给 AI 之前，先说清楚它能改哪里、结果怎么验。这里用公开仓库练习写项目说明、拆任务和审代码。

## 从 AI-001 开始

**首篇已上线教程 · [AI-001　我的 AGENTS.md 里，哪些话值得留下？](03-context-engineering/ai-001-agents-md/)** · [在线阅读 AI-001](https://www.mcai-labs.com/ai-coding/ai-001/)

用 MoteMQ 的主题名校验练习写 AGENTS.md，再用 Rust 测试核对 AI 的回答。

## 章节与练习

目录开头的 `01` 到 `09` 对应主题。`01-getting-started` 先上手工具，`02-prompt-engineering` 写清这一次的目标、约束和验收方法，`03-context-engineering` 整理跨任务复用的项目约定与资料。

`AI-001`、`AI-002` 是本栏目连续编排的课号，同一章可以收录多篇。AI-001 讲跨任务复用的项目约定，归在 `03-context-engineering`。首次阅读从上方的 AI-001 入口开始，后续课时的前置要求见[AI 编程实战选题与路线](https://github.com/MCAI-Labs/roadmap/blob/main/series/content-roadmap.md#ai-编程实战)。

各章都有一项入门练习和自查目标。首批 AI-001～AI-010 已配齐正文和复跑步骤，后续计划仍按主题归档。

| 章节目录 | 动手试试 | 已上线课时 | 计划课时 |
| --- | --- | --- | --- |
| [01 · 工具入门](./01-getting-started/) | 给同一段函数提两个问题，比较只给代码和附上测试时的答案。 | [AI-002 · 接手一个陌生的 Rust 仓库，给 AI 哪几份文件就够了？](01-getting-started/ai-002-context-packet/) | — |
| [02 · 提示词与需求](./02-prompt-engineering/) | 把“优化刷新”改写成包含像素格式、缓冲上限和验收方法的要求。 | [AI-003 · 怎么把「优化刷屏」改成一张能验收的任务单？](02-prompt-engineering/ai-003-display-task/) | — |
| [03 · 项目上下文](./03-context-engineering/) | 区分长期约定和这一次的任务。 | [AI-001 · 我的 AGENTS.md 里，哪些话值得留下？](03-context-engineering/ai-001-agents-md/) | AI-021～AI-030 · 仓库上下文（阶段规划） |
| [04 · 编程助手](./04-coding-agents/) | 用 Codex 或 Claude Code 对同一份公开源码做只读分析。 | [AI-004 · 模型说「源码里是这么写的」，我从哪行开始核对？](04-coding-agents/ai-004-source-citations/) | — |
| [05 · 可复用技能](./05-skills/) | 把重复的测试报告整理成输入、步骤、输出三部分。 | [AI-008 · 哪种重复工作值得做成一个 Skill？](05-skills/ai-008-repeatable-skill/) | — |
| [06 · MCP 工具](./06-mcp/) | 给一个只读文档查询工具设计参数、返回值和找不到文档时的例子。 | [AI-009 · 给 AI 一个只读源码查询工具，怎么处理找不到文件？](06-mcp/ai-009-source-reader/) | — |
| [07 · 智能体协作](./07-agent-workflows/) | 让一个助手列测试，另一个只检查漏掉的边界。 | [AI-010 · 如何把一次实验交给另一个人或 AI 独立复验？](07-agent-workflows/ai-010-experiment-handoff/) | — |
| [08 · 验证与审查](./08-engineering/) | 故意漏掉一次不足整行的刷新，检查现有测试能否发现。 | [AI-005 · 先让 AI 写测试，能提前发现哪些误解？](08-engineering/ai-005-window-tests/)<br>[AI-006 · 64 列时一切正常，为什么评审还要试 65 列？](08-engineering/ai-006-row-boundaries/)<br>[AI-007 · AI 列了十条评审意见，哪些有证据值得采纳？](08-engineering/ai-007-review-evidence/) | — |
| [09 · 综合实践](./09-projects/) | 给 Rust 命令行工具设计一个只读的配置检查子命令。 | 暂无 | AI-091～AI-100 · 完整工程案例（阶段规划） |

## 配套资料

[课程模板](https://github.com/MCAI-Labs/roadmap/blob/main/templates/lesson.md) · [任务模板](templates/task.md) · [只读审查提示词](prompts/review.md) · [对照实验记录](resources/comparison.md)

[学习路线](https://github.com/MCAI-Labs/roadmap/blob/main/learning-paths/ai-coding.md) · [全部课程](https://github.com/MCAI-Labs/roadmap) · [参与贡献](CONTRIBUTING.md) · [许可](LICENSE) · [MCAI Labs](https://github.com/MCAI-Labs)

---

原创代码采用 MIT，原创教程采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。转载或改编请署名、链接原文与许可，并注明修改。详见 [LICENSE](LICENSE)。
