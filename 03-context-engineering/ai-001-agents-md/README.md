# AI-001 · 我的 AGENTS.md 里，哪些话值得留下？

皮哥 · 沐宸AI · AI 编程实战 / 上下文工程

**摘要**　换个任务仍然能帮你做决定的规则，写进 `AGENTS.md`。今天查哪个函数，留在任务单里。能用输入和输出判对错的边界，写成测试。这一课拿 MoteMQ 做练习，看看为什么 172 个字符能通过校验，171 个反而失败。

**English summary**　Keep reusable project rules in `AGENTS.md`, put one-off instructions in the task, and turn boundary cases into tests. Compare two prompts on the same Rust function. In this MoteMQ revision, the function counts UTF-8 bytes, so a 172-character name can pass while a 171-character name fails.

## 01 · 先把一句话拆开

假设你要把这条要求写进仓库。

> 查代码时先别改文件。这次只看 `valid_topic_name`。记住，171 个「屏」应该被拒绝。

明天要是改查控制台的连接列表，哪一句还能用？

| 去处 | 可以怎么写 | 为什么 |
| --- | --- | --- |
| `AGENTS.md` | 查询和解释默认只读。给出文件路径与函数名，说明是否运行过测试。 | 换个模块，仍然知道该怎么查、交付什么证据。 |
| [本次任务单](../../templates/task.md) | 只看 `valid_topic_name`，比较两组主题名。 | 下次查控制台时，函数名就过期了。 |
| [回归测试](cases.rs) | `assert!(!valid_topic_name(&"屏".repeat(171)));` | 即使没人记得提醒 AI，改错长度单位也能被测试发现。 |

试着把第二行遮住。第一行仍然有用，这就是值得留下的部分。

## 02 · 去源码里找依据

两轮都使用 MoteMQ 提交 [`76953bc`](https://github.com/byx-darwin/motemq/commit/76953bc4342d74faf73415010164ef3747ddb71d)。先把下面的文件路径和函数原文交给助手，答案留到做完实验再看。

`crates/mqtt-protocol/src/lib.rs` · [第 24–27 行](https://github.com/byx-darwin/motemq/blob/76953bc4342d74faf73415010164ef3747ddb71d/crates/mqtt-protocol/src/lib.rs#L24-L27)

```rust
/// A concrete topic for publication, a Will or a Response Topic.
pub fn valid_topic_name(topic: &str) -> bool {
    !topic.is_empty() && topic.len() <= 512 && !topic.contains(['#', '+', '\0'])
}
```

**核对时再打开这些链接**

- [仓库约定，第 9–23 行](https://github.com/byx-darwin/motemq/blob/76953bc4342d74faf73415010164ef3747ddb71d/AGENTS.md#L9-L23) 写明查询默认只读，还告诉你正式控制台页面在哪里改。上表是教学改写。
- [PUBLISH 解析，第 700–721 行](https://github.com/byx-darwin/motemq/blob/76953bc4342d74faf73415010164ef3747ddb71d/crates/mqtt-protocol/src/lib.rs#L700-L721) 展示了调用条件。解析器只对非空主题调用这个函数，空主题还会检查主题别名。
- [Rust 的 str::len](https://doc.rust-lang.org/std/primitive.str.html#method.len) 说明长度单位。可以先猜一猜，把 `len()` 换成 `chars().count()` 会让哪个用例失败。

## 03 · 同一个问题，问两次

只做对话练习不需要装 Rust，也不用启动消息服务。选同一模型和相同工具设置，开两段独立对话。两次都只提供上面的文件路径、注释和函数。关闭额外仓库上下文，避免助手提前读到答案。

**A 轮**　附上相同源码后，发送这份任务。

```text
只分析 valid_topic_name，不改文件。比较 512 个 a 和 171 个「屏」。
解释长度单位，给出一组刚好通过和一组刚好超限的输入。
这个函数能用来判断订阅过滤器是否合法吗？
```

**B 轮**　另开对话。在同一份任务前只加下面这段，源码和任务原文保持不变。

```text
项目约定
查询和解释默认只读。回答时引用文件路径和函数名。
区分源码推导和实际运行结果。证据不够时，写明还缺什么。
```

用[对照记录表](../../resources/comparison.md)逐项打分。先保存两份回答，再运行下一节的测试。这里手动加入约定，方便控制变量。两轮都答对也有价值，不必硬分高下。

## 04 · 用 Rust 核对答案

**先猜再跑。** 一个「屏」占 3 个 UTF-8 字节，一个 a 占 1 字节。170 个「屏」加 aa 有 172 个字符，却刚好占 512 字节。171 个「屏」只有 171 个字符，却占 513 字节。

在 macOS、Linux 或 WSL 中准备 Git、`rustc`（支持 Rust 2021）、curl 和 `sha256sum` 或 `shasum`。从没有同名子目录的目录开始，已有仓库可直接进入课时目录。

```sh
git clone --depth 1 https://github.com/MCAI-Labs/ai-coding.git
cd ai-coding/03-context-engineering/ai-001-agents-md
rustc --version
sh verify.sh
```

[验证脚本](verify.sh)从 GitHub 下载固定版本的单个源文件，校验 SHA-256，提取第 25–27 行，和[五组测试](cases.rs)一起编译。临时目录退出时自动清理。已有包含该提交的 MoteMQ 仓库时，可在课时目录改用下面的命令，将路径换成本地仓库根目录。

```sh
sh verify.sh /path/to/motemq
```

**预期与实测**　下表按函数返回值记录，拒绝非法输入也算测试通过。

| 输入 | 预期 | 本机实测 | 测试名 |
| --- | --- | --- | --- |
| 512 个 a、513 个 a | 通过、拒绝 | 通过、拒绝 | `ascii_limit` |
| 170 个「屏」加 aa、171 个「屏」、170 个「屏」加 aaa | 通过、拒绝、拒绝 | 通过、拒绝、拒绝 | `utf8_limit` |
| 空字符串 | 拒绝 | 拒绝 | `empty_name` |
| `room/+/temp`、`room/#`、含空字符的 `a\0b` | 全部拒绝 | 全部拒绝 | `reserved_characters` |
| `room/温度` | 通过 | 通过 | `ordinary_name` |

在 macOS 上使用 rustc 1.100.1，输出关键部分如下。

```text
test result: ok. 5 passed; 0 failed
```

**反过来试一次。** 我在临时副本里只把 `topic.len()` 换成 `topic.chars().count()`，用同一组测试重跑。结果是 4 组通过，只有 `utf8_limit` 失败。纯英文的边界测试没能发现这处错误。

这 5 组测试只验证该版本的独立函数。没有启动 Broker、连接智慧屏或测量模型表现。两轮回答和评分由你在自己的环境中记录。

## FAQ · 常见问题

### 512 字节要写进 AGENTS.md 吗？

我会把它写进边界测试，再在项目约定里告诉助手该跑哪组测试。512 是这个版本的函数上限，不能推广为 MQTT 的通用限制。

### 为什么只测英文容易漏掉问题？

对纯 ASCII，字节数和字符数相同。把长度判断误改为字符计数后，513 个 a 仍会被拒绝，171 个「屏」却会通过。`utf8_limit` 就是用来区分这两种实现的。

### 为什么 room/+/temp 会被拒绝？

这里检查的是具体主题名，函数排除了 `+`、`#` 和空字符。订阅过滤器有自己的规则，不能拿这个结果判断订阅请求。

### B 轮更高分，能证明工具自动读取了 AGENTS.md 吗？

不能。B 轮把约定手动放进了对话。要验证自动加载，需要在实际工具中核对工作目录、加载范围和生效的指令，再用未粘贴约定的新对话检查。

### 下载失败或提示 Source SHA-256 mismatch 怎么办？

先检查网络和 GitHub 的访问限制。已有本地仓库就使用带路径的命令。若 Git 找不到提交，检查是否为浅克隆。校验失败时先核对版本与文件内容，保留校验步骤。

## 练习与参考解法

把任务换成「查一下手机上为什么看不全控制台的连接列表」。前面三条要求，你会保留什么？

<details>
<summary>查看参考解法</summary>

保留只读查询、标注路径和区分实测与推断的约定。根据[项目说明](https://github.com/byx-darwin/motemq/blob/76953bc4342d74faf73415010164ef3747ddb71d/AGENTS.md#L23)，从 `apps/web` 的正式页面入手。把复现窗口宽度、期望看到的字段写进本次任务。没有浏览器复现证据时，只列可能原因和验证办法。主题名长度测试留在协议模块。

</details>

## 下一步

读 [OS-001 · MoteMQ 怎样判断一个主题名能不能用？](https://github.com/MCAI-Labs/open-source-lab/tree/main/projects/motemq/os-001-topic-name)，从函数跟到调用点，再核对协议解析行为。

[AI 编程目录](../../README.md) · [学习导航](https://github.com/MCAI-Labs/roadmap) · [通用课程模板](https://github.com/MCAI-Labs/roadmap/blob/main/templates/lesson.md)

沐宸AI · 皮哥及贡献者。原创教程采用 CC BY 4.0，原创测试与脚本采用 MIT，引用源码沿用上游许可。详见[许可说明](../../LICENSE)。
