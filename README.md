# 🤖 AI 编程 · 沐宸AI

[沐宸AI 技术网站](https://mcai-labs.github.io/) · [AI 编程实战专栏](https://mcai-labs.github.io/ai-coding/) · [在线阅读 AI-001](https://mcai-labs.github.io/ai-coding/ai-001/)

一个需求交给 AI 之前，先说清楚它能改哪里、结果怎么验。这里用公开仓库练习写项目说明、拆任务和审代码。

**第一课 · [AI-001　我的 AGENTS.md 里，哪些话值得留下？](03-context-engineering/ai-001-agents-md/)**

用 MoteMQ 的主题名校验练习写 AGENTS.md，再用 Rust 测试核对 AI 的回答。

## 章节与练习

每章提供一项练习和自查目标，完整教程从 AI-001 开始。

| 章节 | 动手试试 |
| --- | --- |
| [工具入门](./01-getting-started/) | 给同一段函数提两个问题，比较只给代码和附上测试时的答案。 |
| [提示词与需求](./02-prompt-engineering/) | 把“优化刷新”改写成包含像素格式、缓冲上限和验收方法的要求。 |
| [项目上下文](./03-context-engineering/) | 区分长期约定和这一次的任务。 |
| [编程助手](./04-coding-agents/) | 用 Codex 或 Claude Code 对同一份公开源码做只读分析。 |
| [可复用技能](./05-skills/) | 把重复的测试报告整理成输入、步骤、输出三部分。 |
| [MCP 工具](./06-mcp/) | 给一个只读文档查询工具设计参数、返回值和找不到文档时的例子。 |
| [智能体协作](./07-agent-workflows/) | 让一个助手列测试，另一个只检查漏掉的边界。 |
| [验证与审查](./08-engineering/) | 故意漏掉一次不足整行的刷新，检查现有测试能否发现。 |
| [综合实践](./09-projects/) | 给 Rust 命令行工具设计一个只读的配置检查子命令。 |

## 配套资料

[课程模板](https://github.com/MCAI-Labs/roadmap/blob/main/templates/lesson.md) · [任务模板](templates/task.md) · [只读审查提示词](prompts/review.md) · [对照实验记录](resources/comparison.md)

[学习路线](https://github.com/MCAI-Labs/roadmap/blob/main/learning-paths/ai-coding.md) · [全部课程](https://github.com/MCAI-Labs/roadmap) · [参与贡献](CONTRIBUTING.md) · [许可](LICENSE) · [MCAI Labs](https://github.com/MCAI-Labs)

---

原创代码采用 MIT，原创教程采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。转载或改编请署名、链接原文与许可，并注明修改。详见 [LICENSE](LICENSE)。
