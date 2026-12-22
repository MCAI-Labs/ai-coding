# AI-005 · 先让 AI 写测试，能提前发现哪些误解？

皮哥 · AI 编程实战 · 先读 AI-003、ER-002 · 需要 Cargo 与 Python 3

**摘要**　先写好命令和像素流的验收条件，再尝试修改实现。给真实 MoteFrame 驱动注入「同窗口不发 RAMWR」的错误，原版测试通过，错误版少了第八条命令而失败，恢复后通过。

**English summary**　The baseline MoteFrame test passes. A fault that skips RAMWR for identical consecutive windows drops the final command and fails the same test; restoring the driver makes it pass again.

**发布日期**　2026-12-22

## 01 · 先定验收条件

把任务描述交给 AI：「给同窗口分别写两种颜色，允许复用坐标命令，每次写入都要带 0x2C，输出命令和像素字节的断言。」评审时同时看命令、参数和颜色数据。像素记录器收到颜色，并不足以证明总线命令完整。

## 02 · 从源码找到依据

| 要核对的结论 | 可复查的来源 | 适用范围 |
| --- | --- | --- |
| 窗口记录决定是否重发坐标 | [send 实现](https://github.com/byx-darwin/moteframe/blob/492b937d2210599caca4ff0671f00da1b052484f/crates/moteframe-display/src/lib.rs#L181-L246) | 固定 MoteFrame 模拟驱动 |
| 在最后两次用相同窗口和不同颜色 | [命令与像素断言](https://github.com/byx-darwin/moteframe/blob/492b937d2210599caca4ff0671f00da1b052484f/crates/moteframe-display/tests/stream.rs#L173-L217) | 8×8，偏移 (2,1)，合成像素 |

## 03 · 动手复跑

使用可丢弃的新 clone 运行 [mutant.py](mutant.py)。脚本先跑原版测试，再在副本内注入条件，最后恢复并复验。Mac arm64、Rust 1.100.1、Python 3.9；预取依赖后测试离线。

```sh
(
set -e
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
git clone https://github.com/byx-darwin/moteframe.git "$scratch/moteframe"
git -C "$scratch/moteframe" checkout --detach 492b937d2210599caca4ff0671f00da1b052484f
cargo fetch --locked --manifest-path "$scratch/moteframe/Cargo.toml"
python3 08-engineering/ai-005-window-tests/mutant.py "$scratch/moteframe"
git -C "$scratch/moteframe" diff --exit-code
)
```

## 04 · 怎么验证结果

| 输入或操作 | 预期 | 本次观察 | 依据 |
| --- | --- | --- | --- |
| 原版 | 命令与像素全匹配 | 1 通过 | 末次写 `0xDE 0xF0` |
| 同窗口跳过 0x2C | 命令回归失败 | 实际 7 条，预期 8 条 | 缺末尾的 `(44, [])` |
| 恢复原版 | 同一检查再通过 | 1 通过，源码差异为空 | 原始行为复验 |

测试日志以十进制显示命令 44，即 0x2C。该实验检查模拟命令顺序，真机上的寻址、像素显示和时序另有验证条件。

## FAQ · 常见问题

### 为什么传了新颜色还得发 0x2C？

驱动为每次窗口写入提供显式的 RAM 写入起点。坐标可缓存，开启写入的命令单独断言。

### 先写测试就能发现所有误解吗？

它只能发现已表达成断言的误解。用一次有意改变行为的试验检验这条断言是否真能失败。

## 练习与参考解法

如果用总命令数代替逐项断言，有什么错误仍会通过？

<details>
<summary>查看参考解法</summary>

把最后一条 0x2C 错用成别的命令时总数一致。对 opcode 和参数做逐项比较。

</details>

## 下一步

[ER-002 · 窗口缓存](https://www.mcai-labs.com/embedded-rust/er-002/) · [栏目目录](../../README.md) · [学习路线](https://www.mcai-labs.com/roadmap/)

原创教程采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，本仓库原创实验代码采用 MIT，详见 [LICENSE](../../LICENSE)。上游代码保留各自许可。
