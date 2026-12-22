# AI-004 · 模型说「源码里是这么写的」，我从哪行开始核对？

皮哥 · AI 编程实战 · 先读 AI-002 · 需要 Rust、Git 和 Python 3

**摘要**　把引用钉到提交、文件、函数和输入。MoteMQ 两个真实校验函数对 `sensor/+/temp` 给出不同答案，五组合成输入复查了发布主题名与订阅过滤器的边界。

**English summary**　Five sample inputs exercise the exact published MoteMQ topic-name and filter functions. A plus wildcard fails topic-name validation but passes filter validation in the pinned source.

**发布日期**　2026-12-22

## 01 · 先定验收条件

评审时要求一句话只做一项判定。例如「允许 +」先补全主语：发布用的普通主题名，还是订阅用的过滤器？提交、路径、行号跟着结论走。

## 02 · 从源码找到依据

| 要核对的结论 | 可复查的来源 | 适用范围 |
| --- | --- | --- |
| 普通主题名拒收通配符 | [valid_topic_name](https://github.com/byx-darwin/motemq/blob/76953bc4342d74faf73415010164ef3747ddb71d/crates/mqtt-protocol/src/lib.rs#L25-L27) | 函数输入是主题字符串 |
| 过滤器按层级校验通配符 | [valid_filter](https://github.com/byx-darwin/motemq/blob/76953bc4342d74faf73415010164ef3747ddb71d/crates/mqtt-auth/src/lib.rs#L172-L183) | 函数输入是过滤器字符串 |

## 03 · 动手复跑

从本仓库根目录运行。[verify.py](verify.py) 从固定提交抽出这两个函数并交给 rustc；使用 macOS arm64、Rust 1.100.1、Python 3.9。初次克隆联网，编译与运行不启动 MQTT 服务。

```sh
(
set -e
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
git clone https://github.com/byx-darwin/motemq.git "$scratch/motemq"
git -C "$scratch/motemq" checkout --detach 76953bc4342d74faf73415010164ef3747ddb71d
python3 04-coding-agents/ai-004-source-citations/verify.py "$scratch/motemq"
)
```

## 04 · 怎么验证结果

| 输入或操作 | 预期 | 本次观察 | 依据 |
| --- | --- | --- | --- |
| `sensor/room1/temp` | 两处允许 | true、true | 普通层级 |
| `sensor/+/temp` | 发布拒绝，过滤器接受 | false、true | `+` 独占一层 |
| `sensor/#/temp` | 两处拒绝 | false、false | `#` 之后仍有层级 |
| `sensor/#` 与空串 | 前者仅过滤器接受；后者都拒绝 | false、true；false、false | 共 5 组均通过 |

这两个函数的路径分别是协议与授权 crate，不能由这些布尔值推导权限、消息路由或投递结果。版本检查失败时先确认 checkout 是否正确。

## FAQ · 常见问题

### 正确的行号就够了吗？

还要跑能区分两条路径的输入。通配符样例比两处都通过的普通字符串更容易发现引用错位。

### 测试为什么不直接运行 Broker？

需要验证的是两个纯校验函数。路由和投递需另找对应的接入测试。

## 练习与参考解法

遇到「MoteMQ 允许把 sensor/+/temp 当发布主题」的评论，怎么回复？

<details>
<summary>查看参考解法</summary>

贴 `valid_topic_name` 的固定版本行号和 `false` 回执，再指出 `true` 来自 `valid_filter`。

</details>

## 下一步

[OS-001 · MoteMQ 主题名](https://www.mcai-labs.com/open-source-lab/os-001/) · [栏目目录](../../README.md) · [学习路线](https://www.mcai-labs.com/roadmap/)

原创教程采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，本仓库原创实验代码采用 MIT，详见 [LICENSE](../../LICENSE)。上游代码保留各自许可。
