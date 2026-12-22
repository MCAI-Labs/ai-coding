# AI-008 · 哪种重复工作值得做成一个 Skill？

皮哥 · AI 编程实战 · 先读 AI-003、AI-007 · 需要 Python 3

**摘要**　适合封装的任务有稳定输入、输出和可判断的失败。这次离线运行沐宸AI公众号 Skill：图文和贴图各保存一次，重复运行复用回执，缺原文链接时预览中止。

**English summary**　The WeChat skill's local mock verifies one create for each draft type, reuses receipts on replay, and produces no preview when the article source URL is omitted.

**发布日期**　2026-12-22

## 01 · 先定验收条件

同一篇稿件常走「清单 → 排版预览 → 核对」三步。先保证一个清单对应一个内容编号和明确图片顺序。把原文链接、图片规格和标题写成输入契约，用隔离测试跑一遍才决定复用。

## 02 · 从源码找到依据

| 要核对的结论 | 可复查的来源 | 适用范围 |
| --- | --- | --- |
| 图文清单约束与预览 | [Plan 与渲染实现](../mcai-wechat/scripts/paper.py) | 清单和本地图片 |
| 重复执行与影像测试 | [本机测试](../mcai-wechat/scripts/test_workflow.py) | Fake 接收请求，回执落到临时目录 |

## 03 · 动手复跑

从本仓库根目录执行。Mac arm64、Python 3.9，所有网络响应由现有测试替身提供。[verify.py](verify.py) 另外删除 `source_url` 并试跑本地预览。

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 05-skills/mcai-wechat/scripts -v
PYTHONDONTWRITEBYTECODE=1 python3 05-skills/ai-008-repeatable-skill/verify.py
```

## 04 · 怎么验证结果

| 输入或操作 | 预期 | 本次观察 | 依据 |
| --- | --- | --- | --- |
| 图文和贴图各首次执行 | 各写一次模拟草稿 | `add=2 upload=6` | `test_both_types_and_repeat` |
| 两份分别重复运行 | 用已知回执核对 | 两个 `reused`，调用计数维持 | 同一清单和回执 |
| 图文缺 `source_url` | 及早失败 | `exit=1 preview_exists=False` | 本课脚本 |
| 写入结果未知 | 拒绝盲目再次创建 | 测试通过 | `test_unresolved_submit_cannot_repeat` |

原有 17 项测试全部通过。这里只复跑预览和模拟工作流，真实账号权限、平台发布和手机样式有各自的验收过程。

## FAQ · 常见问题

### Skill 要把每一步都自动化吗？

人工确认也是流程的一步。以预览、校验和复用回执这些稳定步骤起步。

### 为什么重复执行之前要固定内容编号？

标题可编辑。稳定编号与回执一起用于防止同一稿件在重试中变成第二份。

## 练习与参考解法

替换模拟贴图第三张图片为第一张，预览流程应该在哪一步给出错误？

<details>
<summary>查看参考解法</summary>

先验证素材是否有三张不同图片。运行 `test_media_requires_three_distinct_images`，再解释为什么应在提交前失败。

</details>

## 下一步

[公众号 Skill 源码](../mcai-wechat/) · [栏目目录](../../README.md) · [学习路线](https://www.mcai-labs.com/roadmap/)

原创教程采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，本仓库原创实验代码采用 MIT，详见 [LICENSE](../../LICENSE)。上游代码保留各自许可。
