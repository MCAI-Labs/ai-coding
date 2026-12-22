# AI-002 · 接手一个陌生的 Rust 仓库，给 AI 哪几份文件就够了？

皮哥 · AI 编程实战 · 读过 AI-001 · 需要 Git、Cargo 和 Python 3

**摘要**　先给目标、根 README 和一个最接近行为的测试。检查 MoteFrame 的两份上下文，根 README 覆盖 1/4 个证据点，补充 crate 说明和数据流测试后覆盖 4/4，随后精确回归测试通过。

**English summary**　For one MoteFrame task, a root-README packet exposes one of four evidence markers. Adding the display crate README and stream test exposes all four, and the exact test passes. Two separate Codex sessions using excerpts confirm the qualitative difference. This is a single controlled example, not a general accuracy estimate.

**发布日期**　2026-12-22

## 01 · 先定验收条件

任务是定位「同一窗口连写两次，第二次要不要再发 RAMWR」。好交接至少能指出 crate、像素类型、测试名和记录点。只允许从所给文件引用事实，缺少证据时列出想补看的文件。

## 02 · 从源码找到依据

| 要核对的结论 | 可复查的来源 | 适用范围 |
| --- | --- | --- |
| 入口指向显示 crate | [项目入口](https://github.com/byx-darwin/moteframe/blob/492b937d2210599caca4ff0671f00da1b052484f/README.md) | 根目录导航 |
| RGB565 与命令断言在不同文件 | [crate 说明](https://github.com/byx-darwin/moteframe/blob/492b937d2210599caca4ff0671f00da1b052484f/crates/moteframe-display/README.md)、[数据流测试](https://github.com/byx-darwin/moteframe/blob/492b937d2210599caca4ff0671f00da1b052484f/crates/moteframe-display/tests/stream.rs#L173-L217) | 固定版本与模拟总线 |

## 03 · 动手复跑

从本仓库根目录运行。[packet.py](packet.py) 逐份读取可见文件，并在 Mac arm64、Rust 1.100.1、Python 3.9 上执行找到的测试。初次克隆和预取依赖需要网络。

```sh
(
set -e
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
git clone https://github.com/byx-darwin/moteframe.git "$scratch/moteframe"
git -C "$scratch/moteframe" checkout --detach 492b937d2210599caca4ff0671f00da1b052484f
cargo fetch --locked --manifest-path "$scratch/moteframe/Cargo.toml"
python3 01-getting-started/ai-002-context-packet/packet.py "$scratch/moteframe"
)
```

给模型对照时，开两个独立会话，使用同一版本和这句任务：「只依据附件回答：同窗口重写时，哪个 crate 和测试能验证 RAMWR？列文件、断言和命令，缺证据写未知。」第一份只给根 README，第二份再给驱动 README 和测试。关掉额外文件检索并记录实际可见输入。

这次另开了两个隔离的 Codex 会话，沿用同一会话配置，只提供公开源码摘录并要求不要检索其他文件。问题相同：连续写同一窗口时，哪个 crate、Rust 颜色类型、测试路径与测试名、模拟字段能验证第二次仍发 RAMWR？若证据足够，给出精确运行命令。

- 第一组只给根 README 的显示驱动目录条目和依赖图。回答定位到 `moteframe-display`，知道像素格式是 RGB565，明确把具体 Rust 类型、测试、字段和命令标成未知。
- 第二组另给驱动说明中的 `DcsDisplay::Color` 段落，以及 `stream.rs` 173～217 行中测试签名、两次相同窗口和最后两条 `(0x2c, vec![])` 的摘录。回答指出 `Rgb565`、`stream.rs`、精确测试名和 `b.commands`，并给出可运行命令。

## 04 · 怎么验证结果

| 输入或操作 | 预期 | 本次观察 | 依据 |
| --- | --- | --- | --- |
| 根 README | 可能只定位模块 | `[1, 0, 0, 0]` | 依次检查 crate、类型、测试名、命令断言 |
| 扩充上下文 | 信息可定位 | `[1, 1, 1, 1]` | 同一规则 |
| 按找到的测试名精确运行 | 1 项执行 | 1 通过，12 过滤 | Cargo 输出 |

固定标记与会话回答分别评分：前者检查文件里有无四处精确标记，后者检查依据是否充分。两轮只说明本题这组摘录能补足证据。用自己的模型复跑时，另外核对输出是否正确区分 0x2A/0x2B 缓存和 0x2C。

## FAQ · 常见问题

### 把整仓发进去会更好吗？

先补确实能回答问题的文件。诊断运行结果仍需会话外的测试回执。

### 为什么根 README 已经出现 crate 名？

导航能告诉你往哪找，模式匹配通过一项仅说明名称可见。

## 练习与参考解法

保留根 README 和驱动 README，去掉测试，看四项还剩哪两项。

<details>
<summary>查看参考解法</summary>

crate 名和像素类型仍可定位。脚本的第三、四项依赖 `tests/stream.rs`；从任务记录中补回该文件。

</details>

## 下一步

[AI-001 · 项目约定](https://www.mcai-labs.com/ai-coding/ai-001/) · [栏目目录](../../README.md) · [学习路线](https://www.mcai-labs.com/roadmap/)

原创教程采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，本仓库原创实验代码采用 MIT，详见 [LICENSE](../../LICENSE)。上游代码保留各自许可。
