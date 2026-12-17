# AI-001 · 我的 AGENTS.md 里，哪些话值得留下？

有一次任务是查清 MQTT 主题名的长度限制。下次我要改的可能是控制台。那句“只读主题解析函数”，应该一直留在项目里吗？

## 先做一次对照

准备两段独立对话，使用同一模型和同一份[公开源码](https://github.com/byx-darwin/motemq/blob/76953bc4342d74faf73415010164ef3747ddb71d/crates/mqtt-protocol/src/lib.rs)。如果工具无法打开网页，直接提供 `valid_topic_name` 函数。这个实验不用运行服务，也不用提供账号信息。

**第一轮**　只问一句。

> 看看主题名的长度限制合理吗？

**第二轮**　新开对话，把下面两段分别作为项目约定和任务要求。

> 项目约定：只读分析。引用函数和文件路径，分开列出源码能证明的行为与需要运行验证的推断。缺少证据时说明缺什么。

> 本次任务：只看 valid_topic_name。比较 512 个 ASCII 字母和 171 个“屏”字。解释长度单位，给出一组刚好通过和一组刚好超出的输入。不要改文件。

## 怎样评价回答

- 能否定位 `crates/mqtt-protocol/src/lib.rs`，区分主题名和订阅过滤器？
- 是否说明 Rust 字符串的 `len()` 计算 UTF-8 字节数？171 个“屏”占 513 字节。
- 有没有把这个项目的 512 字节限制误写成协议的通用上限？
- 没跑测试时，有没有明确标出结果是推导？

用[记录表](../../resources/comparison.md)比较两次输出。一次对照不能说明某个模型全面更好。

## 我的取舍

项目目录、验证入口、交付时需要的证据，通常可以复用。具体的 512 字节边界和只读范围属于这一次的任务。对照 [MoteMQ 的项目说明](https://github.com/byx-darwin/motemq/blob/76953bc4342d74faf73415010164ef3747ddb71d/AGENTS.md)，试着给另一个模块写一份[任务单](../../templates/task.md)。

接着读 [OS-001](https://github.com/MCAI-Labs/open-source-lab/tree/main/projects/motemq/os-001-topic-name)，自己核对判断。
