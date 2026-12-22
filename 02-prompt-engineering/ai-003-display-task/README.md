# AI-003 · 怎么把「优化刷屏」改成一张能验收的任务单？

皮哥 · AI 编程实战 · 先读 AI-001、ER-001 · 需要 Git 与 rustc

**摘要**　把「优化刷屏」具体化为 64×8 RGB565、按行分批、暂存上限 16 字节。固定只改批量，实测模型每批 32→8 个像素时，写调用 16→64 次；缓冲模型 64→16 字节。

**English summary**　A measurable display task fixes a 64-by-8 RGB565 frame and changes only row batch size. The pinned Rust model checks 16 versus 64 writes while the batch buffer falls from 64 to 16 bytes.

**发布日期**　2026-12-22

## 01 · 先定验收条件

任务单写明输入、约束、交付物和失败条件。这里交付一张可运行的对照表与测试，约束是不跨行、不改像素格式、零批量应返回错误。暂存区只计算当前批次的像素载荷。

## 02 · 从源码找到依据

| 要核对的结论 | 可复查的来源 | 适用范围 |
| --- | --- | --- |
| 次数按每行计算 | [embedded-rust 分行模型](https://github.com/MCAI-Labs/embedded-rust/blob/7a808bdc026d1e673a08c19d61bd4bf15e5fbcdb/shared/src/lib.rs) | 合成帧与每批像素数 |
| 真实项目的写入计数口径 | [ER-001 实验](https://www.mcai-labs.com/embedded-rust/er-001/) | 同一帧与两种批量 |

## 03 · 动手复跑

从仓库根目录运行，[check.rs](check.rs) 链接固定版本的公开计算库。Mac arm64、Rust 1.100.1；克隆后实验离线。

```sh
(
set -e
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
git clone https://github.com/MCAI-Labs/embedded-rust.git "$scratch/embedded"
git -C "$scratch/embedded" checkout --detach 7a808bdc026d1e673a08c19d61bd4bf15e5fbcdb
rustc --edition=2021 --crate-name frame_counts --crate-type rlib "$scratch/embedded/shared/src/lib.rs" -o "$scratch/libframe_counts.rlib"
rustc --edition=2021 --test 02-prompt-engineering/ai-003-display-task/check.rs --extern frame_counts="$scratch/libframe_counts.rlib" -o "$scratch/check"
"$scratch/check"
)
```

## 04 · 怎么验证结果

| 输入或操作 | 预期 | 本次观察 | 依据 |
| --- | --- | --- | --- |
| 64×8、32 / 批 | 2 批/行，缓冲 64 B | 16 次，64 B | 两字节一个像素 |
| 64×8、8 / 批 | 8 批/行，缓冲 16 B | 64 次，16 B | 运行通过 |
| 批量 0、宽 0（批量 32） | 前者无效，后者零写入 | `None`、`Some(0)` | 2 项测试涵盖 |

两种配置都覆盖 512 个像素。工程验收若还要求延迟阈值，应另写目标板、时钟、采样方式与允许的误差。

## FAQ · 常见问题

### 能写「明显更快」作为验收吗？

先选指标。当前只测调用次数和计算缓冲；速度还要实测。

### 只写 16 字节是否足够？

还应给像素格式、帧宽高、是否能跨行和对照参数，才能把差异定位到批量。

## 练习与参考解法

如果把单批上限换成 32 字节，这个模型分别给多少批和多少写？

<details>
<summary>查看参考解法</summary>

RGB565 一批 16 个，每行 4 批，8 行共 32 写。给 `check.rs` 添加 `writes(64, 8, 16)` 的断言。

</details>

## 下一步

[ER-001 · 分批刷屏](https://www.mcai-labs.com/embedded-rust/er-001/) · [栏目目录](../../README.md) · [学习路线](https://www.mcai-labs.com/roadmap/)

原创教程采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，本仓库原创实验代码采用 MIT，详见 [LICENSE](../../LICENSE)。上游代码保留各自许可。
