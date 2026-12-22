# AI-010 · 如何把一次实验交给另一个人或 AI 独立复验？

皮哥 · AI 编程实战 · 先读 AI-007、AI-009、ER-002 · 需要 Git、Cargo 与 Python 3

**摘要**　给复跑者固定版本、最小输入、命令和判定规则。重新运行 ER-002 记录器，产生与已公布基准字节一致的 CSV；冷窗口和缓存窗口分别为 12 和 8 条命令。

**English summary**　Rebuilding the pinned ER-002 recorder reproduces the published CSV byte for byte. An independent checker verifies both opcode sequences, four RAMWR calls per run, and 12 pixel bytes per run.

**发布日期**　2026-12-22

## 01 · 先定验收条件

交接题是：两次对照使用同一窗口序列和像素，只比较缓存是否可复用。接手人先跑原始记录器，再用自己的检查逻辑读取结果。交接时交付完整 CSV，命令计数和与像素有关的证据各自单独写明。

## 02 · 从源码找到依据

| 要核对的结论 | 可复查的来源 | 适用范围 |
| --- | --- | --- |
| 固定输入与逐字节像素比较 | [ER-002 记录器](https://github.com/MCAI-Labs/embedded-rust/blob/7a808bdc026d1e673a08c19d61bd4bf15e5fbcdb/09-graphics/er-002-display-window/downloads/experiment.rs) | Rust 驱动和模拟总线 |
| 可比对的公开基准 | [原始 CSV](https://github.com/MCAI-Labs/embedded-rust/blob/7a808bdc026d1e673a08c19d61bd4bf15e5fbcdb/09-graphics/er-002-display-window/downloads/bus-trace.csv) | 两个模式、opcode 顺序及字节数 |

## 03 · 动手复跑

从本仓库根目录执行，Mac arm64、Rust 1.100.1 与 Python 3.9。克隆与依赖预取需要联网，记录阶段离线。[verify.py](verify.py) 是与生成器分开的结果检查。

```sh
(
set -e
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
git clone https://github.com/byx-darwin/moteframe.git "$scratch/moteframe"
git -C "$scratch/moteframe" checkout --detach 492b937d2210599caca4ff0671f00da1b052484f
cargo fetch --locked --manifest-path "$scratch/moteframe/Cargo.toml"
git clone https://github.com/MCAI-Labs/embedded-rust.git "$scratch/embedded"
git -C "$scratch/embedded" checkout --detach 7a808bdc026d1e673a08c19d61bd4bf15e5fbcdb
reference="$scratch/embedded/09-graphics/er-002-display-window/downloads"
mkdir -p "$scratch/moteframe/crates/moteframe-display/examples"
cp "$reference/experiment.rs" "$scratch/moteframe/crates/moteframe-display/examples/er002_handoff.rs"
cargo run --manifest-path "$scratch/moteframe/Cargo.toml" --offline --locked --quiet -p moteframe-display --example er002_handoff > "$scratch/observed.csv"
python3 07-agent-workflows/ai-010-experiment-handoff/verify.py "$scratch/observed.csv" "$reference/bus-trace.csv"
)
```

## 04 · 怎么验证结果

| 输入或操作 | 预期 | 本次观察 | 依据 |
| --- | --- | --- | --- |
| 冷窗口 | 12 命令、44 命令与参数字节 | `cold_window 12 4 44 12` | 4 次 0x2C、12 像素字节 |
| 缓存窗口 | 8 命令、24 命令与参数字节 | `cached_window 8 4 24 12` | 4 次 0x2C、12 像素字节 |
| 完整 CSV | 同字节且 opcode 顺序一致 | `reference CSV matches` | 生成端另对像素流逐字节断言 |

记录器已在独立的公开仓库副本中由另一位验证者重新跑通，CSV 逐字节一致。只比较 CSV 的像素字节数不能证明颜色顺序相同，记录器内部的像素等值断言提供这条证据。复跑机器上版本不同，应新建回执并列出差异。

## FAQ · 常见问题

### 交给另一位验证者，只发预期表行吗？

还应发固定输入、精确版本、命令与原始记录字段。让验证者自行运行再比对，便于指出前置条件不同。

### CSV 一样能说明真机也一样吗？

它能确认本次模拟行为。上板验收另记板型、屏幕、接线、时钟与逻辑分析仪记录。

## 练习与参考解法

假如缓存行写 8 条命令，但其中只有 3 条 0x2C，怎么判断？

<details>
<summary>查看参考解法</summary>

验收失败。检查 `opcodes` 和 `ramwr_calls` 两个字段，最后一次同窗口仍需要重启 RAM 写入。

</details>

## 下一步

[ER-002 · 原实验](https://www.mcai-labs.com/embedded-rust/er-002/) · [栏目目录](../../README.md) · [学习路线](https://www.mcai-labs.com/roadmap/)

原创教程采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，本仓库原创实验代码采用 MIT，详见 [LICENSE](../../LICENSE)。上游代码保留各自许可。
