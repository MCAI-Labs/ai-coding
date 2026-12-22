# AI-007 · AI 列了十条评审意见，哪些有证据值得采纳？

皮哥 · AI 编程实战 · 先读 AI-004、AI-006 · 需要 Git 与 Cargo

**摘要**　把评审意见拆成可核对的判定。对照 MoteFrame 公开源码和 13 项驱动测试，示范怎样记录运行证据、源码依据和仍待验证的性能或实机说法。

**English summary**　Ten illustrative review claims are checked against pinned MoteFrame source and a real 13-test stream suite. Trace claims have host evidence; timing, power and panel compatibility remain open.

**发布日期**　2026-12-22

## 01 · 先定验收条件

评审一张「使用窗口缓存能更快刷屏」的合成变更说明。逐条写触发条件、观察预期、来源和检查环境。下面十条用于演练，不把示例意见当成模型测评。

## 02 · 从源码找到依据

| 要核对的结论 | 可复查的来源 | 适用范围 |
| --- | --- | --- |
| 局部窗口坐标与写 RAM | [驱动 send](https://github.com/byx-darwin/moteframe/blob/492b937d2210599caca4ff0671f00da1b052484f/crates/moteframe-display/src/lib.rs#L181-L246) | 源代码约束 |
| 地址、拒写、恢复与像素记录 | [完整 stream 测试](https://github.com/byx-darwin/moteframe/blob/492b937d2210599caca4ff0671f00da1b052484f/crates/moteframe-display/tests/stream.rs) | 主机模拟 |

## 03 · 动手复跑

从仓库根目录执行，Mac arm64、Rust 1.100.1。依赖已预取后测试断网也可复跑。

```sh
(
set -e
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
git clone https://github.com/byx-darwin/moteframe.git "$scratch/moteframe"
git -C "$scratch/moteframe" checkout --detach 492b937d2210599caca4ff0671f00da1b052484f
cargo fetch --locked --manifest-path "$scratch/moteframe/Cargo.toml"
cargo test --manifest-path "$scratch/moteframe/Cargo.toml" --offline --locked -p moteframe-display --test stream
)
```

## 04 · 怎么验证结果

| 输入或操作 | 预期 | 本次观察 | 依据 |
| --- | --- | --- | --- |
| 1. 右下终点使用包含式坐标 | 模拟参数能体现尾端 | 运行证据 | `test_should_send_inclusive_window_and_big_endian_pixels_in_chunks` |
| 2. 越界与长度不符不会写总线 | 记录器空 | 运行证据 | `test_should_reject_bad_rectangle_or_length_before_io` |
| 3. RGB565 大端发送 | 高字节先到 | 运行证据 | 字节流测试 |
| 4. 同窗口只复用地址 | 末次仍有 0x2C | 运行证据 | `test_should_reuse_unchanged_axes_but_restart_ram_for_every_write` |
| 5. 像素写入失败后应初始化 | 旧状态失效 | 运行证据 | `test_should_invalidate_display_after_pixel_transfer_failure` |
| 6. 暂存数组是 64 字节 | 32 个二字节元素 | 源码依据 | `[[0; 2]; 32]` |
| 7. 空间边界按物理偏移求坐标 | 先检查再计算 | 源码和运行证据 | `test_should_check_physical_offset_overflow` |
| 8. 缓存让真机帧率翻倍 | 需固定负载测帧率 | 还需验证 | 当前只有命令计数 |
| 9. 第一帧功耗降低 | 需仪器采样 | 还需验证 | 无电流与时间数据 |
| 10. 所有 RGB565 屏均能用 | 需面板数据表和初始化测试 | 还需验证 | 调用方选择兼容面板 |

13 项通过。评审回执可直接记录测试名和固定版本；即便模拟已过，也要给仍待硬件验证的意见留出独立验收项。

## FAQ · 常见问题

### 只读评审怎么拿到运行证据？

在可丢弃的公开源码副本执行现成测试，并记录命令、版本、输入和结果。

### 一条评论可以同时有源码和运行证据吗？

可以。引用说明实现方式，针对输入的回归输出说明当次行为；证据互相补充。

## 练习与参考解法

有人把「像素传输失败」改成「首次坐标命令失败」，沿用同一个测试名行不行？

<details>
<summary>查看参考解法</summary>

需要核对注入点。查 `test_should_propagate_bus_failure_and_require_reinitialization`，比较命令失败与像素失败各对应的构造。

</details>

## 下一步

[ER-002 · 命令实际记录](https://www.mcai-labs.com/embedded-rust/er-002/) · [栏目目录](../../README.md) · [学习路线](https://www.mcai-labs.com/roadmap/)

原创教程采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，本仓库原创实验代码采用 MIT，详见 [LICENSE](../../LICENSE)。上游代码保留各自许可。
