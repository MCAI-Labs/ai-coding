# AI-009 · 给 AI 一个只读源码查询工具，怎么处理找不到文件？

皮哥 · AI 编程实战 · 先读 AI-004、AI-008 · 需要 Git 与 Python 3

**摘要**　给只读查询工具提供固定版本、相对路径和明确行号。MoteFrame 实验返回命中、无结果、同名冲突、行范围无效四种状态，调用者可据此补齐输入。

**English summary**　A local read-only handler checks four outcomes against a pinned MoteFrame snapshot: found, missing, ambiguous, and out-of-bounds. MCP transport is outside this experiment.

**发布日期**　2026-12-22

## 01 · 先定验收条件

取名字给模型时，它可能只给 `README.md`，也可能提供完整相对路径。工具先匹配允许查询的公开目录，再读固定 Git 对象。命中返回真实版本和行数；同名时交还候选路径，让调用者重新选。

## 02 · 从源码找到依据

| 要核对的结论 | 可复查的来源 | 适用范围 |
| --- | --- | --- |
| 173～175 行是固定的窗口测试 | [测试源码行](https://github.com/byx-darwin/moteframe/blob/492b937d2210599caca4ff0671f00da1b052484f/crates/moteframe-display/tests/stream.rs#L173-L217) | 样本来自 MoteFrame 发布源码 |
| 无写操作和可分支的结果 | [处理函数](reader.py) | 给 MCP `tools/call` 包装时可复用，但本课仅运行处理函数 |

## 03 · 动手复跑

从本仓库根目录执行。Mac arm64、Python 3.9；初次 clone 联网，后续只用 `git show` 读已限定的本地对象。

```sh
(
set -e
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
git clone --no-checkout https://github.com/byx-darwin/moteframe.git "$scratch/moteframe"
python3 06-mcp/ai-009-source-reader/reader.py "$scratch/moteframe"
)
```

## 04 · 怎么验证结果

| 输入或操作 | 预期 | 本次观察 | 依据 |
| --- | --- | --- | --- |
| `stream.rs` 173～175 | 找到唯一匹配并返回行 | `found`，含测试名 | 路径和 40 位版本同回执 |
| `does-not-exist.rs` | 无匹配 | `not_found` | 允许列表 |
| `README.md` | 需要选路径 | `ambiguous`，2 个候选 | display 与 ui |
| `stream.rs` 的第 9999 行 | 报告范围错误 | `range_out_of_bounds`，行数 468 | 不返回虚构行 |

每次最多返回 20 行。生产中还要定义工具权限、接收者可见范围和超时策略。输入超出固定版本会得到 `invalid_request`。

## FAQ · 常见问题

### 为什么不直接返回第一份 README？

两个文件都真的存在，选错会造成貌似正确的引用。返回候选能让调用者继续消歧。

### 行号为什么从 1 开始、两端都包含？

与 GitHub 源码行号一致，回执能直接还原可点击的引用。

## 练习与参考解法

把 `README.md` 的输入改为 `crates/moteframe-ui/README.md`，预期会发生什么？

<details>
<summary>查看参考解法</summary>

唯一命中 UI 说明。保留合法行号，用结果的版本、路径和行范围核对返回。

</details>

## 下一步

[MCP 章节](../README.md) · [栏目目录](../../README.md) · [学习路线](https://www.mcai-labs.com/roadmap/)

原创教程采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，本仓库原创实验代码采用 MIT，详见 [LICENSE](../../LICENSE)。上游代码保留各自许可。
