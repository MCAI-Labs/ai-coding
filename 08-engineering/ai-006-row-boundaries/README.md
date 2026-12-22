# AI-006 · 64 列时一切正常，为什么评审还要试 65 列？

皮哥 · AI 编程实战 · 先读 AI-005、ER-001 · 需要 Git 与 rustc

**摘要**　整除输入会掩盖跨行取整。实跑分行模型和一个错误对照：64×8 每批 32 两者都是 16 次；65×8 时逐行 24 次，整帧 17 次。

**English summary**　At 64 columns, rounding per row and rounding the whole frame both give 16 writes. At 65 columns and eight rows, the valid per-row count is 24 versus the flawed 17.

**发布日期**　2026-12-22

## 01 · 先定验收条件

给 AI 审查一条优化思路：把每行的向上取整移动到像素总数上。查看写入边界是否允许一批同时包含上一行末尾与下一行开头，并用同一批量对照整除和余 1。

## 02 · 从源码找到依据

| 要核对的结论 | 可复查的来源 | 适用范围 |
| --- | --- | --- |
| 边界由写入模型定义 | [writes 与行尾测试](https://github.com/MCAI-Labs/embedded-rust/blob/7a808bdc026d1e673a08c19d61bd4bf15e5fbcdb/shared/src/lib.rs) | 按行发出批次 |
| 错误公式只用于对照 | [本课 check.rs](check.rs) | 不加入上游实现 |

## 03 · 动手复跑

本仓库根目录运行。Mac arm64、Rust 1.100.1；初次克隆之后离线复跑。

```sh
(
set -e
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
git clone https://github.com/MCAI-Labs/embedded-rust.git "$scratch/embedded"
git -C "$scratch/embedded" checkout --detach 7a808bdc026d1e673a08c19d61bd4bf15e5fbcdb
rustc --edition=2021 --crate-name frame_counts --crate-type rlib "$scratch/embedded/shared/src/lib.rs" -o "$scratch/libframe_counts.rlib"
rustc --edition=2021 --test 08-engineering/ai-006-row-boundaries/check.rs --extern frame_counts="$scratch/libframe_counts.rlib" -o "$scratch/check"
"$scratch/check"
)
```

## 04 · 怎么验证结果

| 输入或操作 | 预期 | 本次观察 | 依据 |
| --- | --- | --- | --- |
| 64×8，每批 32 | 整除时公式一致 | 16 / 16 | 2 批/行 |
| 65×8，每批 32 | 每行 2 个整批另加 1 像素 | 24 / 17 | 65×8÷32 向上取整得 17 |
| 宽度 0、批量 0 | 分别空操作和非法配置 | `Some(0)`、`None` | 3 项测试通过 |

用 65 列写回任务单，并附上行尾输入。若另一个 transport 支持整帧连续流，需要按它的真实边界建立自己的实验。

## FAQ · 常见问题

### 如何选边界输入？

先写出刚好装满的值，再加一个像素。也可测刚好少一个的 63 列，留意它有余数但不必与整帧结果相差很大。

### 为什么不让 AI 直接算 65×8？

算数之外还要确认流的结构。24 与 17 都各自对应一个明确的假设。

## 练习与参考解法

把高度改成 1，65 列时两种公式还能分出差别吗？

<details>
<summary>查看参考解法</summary>

不能，两者都为 3。保留大于 1 的高度，再让行末出现余数，才能观察错误假设。

</details>

## 下一步

[ER-001 · 分行模型](https://www.mcai-labs.com/embedded-rust/er-001/) · [栏目目录](../../README.md) · [学习路线](https://www.mcai-labs.com/roadmap/)

原创教程采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，本仓库原创实验代码采用 MIT，详见 [LICENSE](../../LICENSE)。上游代码保留各自许可。
