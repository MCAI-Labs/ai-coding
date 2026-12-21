# 在微信后台定时发表

文章 `news` 和贴图 `newspic` 各自排期。用户确认的事项包括稿件、完整北京时间（日期和时分）、群发通知开启或关闭。用户只说「发表」「今晚」，或只确认其中一项时，先按已授权的草稿范围处理。保留现有草稿，避免新建同名稿。只有用户明确确认两项设置，才传入 `--confirmed`。

```sh
python3 scripts/mcai_wechat.py schedule-plan --kind newspic --title '示例贴图' \
  --beijing-time '2030-06-10 20:00' --notify off --confirmed --out ./private/plan.json
```

`draft_only` 表示只走草稿流程。已有草稿时，用原有回执只读核对；若用户已授权创建且草稿还不存在，按 [稿件清单](manifests.md) 保存。计划文件仅记录用户授权，`ready_for_wechat` 也还没有向微信提交。

## 在微信公众平台操作

1. 核对已登录账号是「沐宸AI」。从「草稿箱 → 文章」或「草稿箱 → 贴图」打开对应原稿。到「发表记录 → 待发表」核对同一稿件的既有排期；已经发表的内容也要排除，避免把同名的旧内容再发。已存在且设置一致的排期直接报告其状态。排期冲突时保留既有安排并报告。
2. 在该稿的发表设置中选平台提供的「定时发表」。确认设置页所用时区、日期和时分，再设置群发通知。关闭群发通知时使用普通定时发表。开启时核对通知设置及用户授权的范围；微信若要求选择范围且用户没有授权，先请用户确认。下拉选项、可排期范围和贴图权限以当前页面为准。若后台不能同时采用已确认的时间和群发选项，先保留草稿。官方草稿发表接口提交的是即时发表任务，定时通过微信设置页完成。
3. 读取最终提交界面的实际值，写成下面的观察记录，再运行 `schedule-review --phase dialog`。观察记录以页面读数填写，不从计划复制。若界面不能核实北京时间和群发开关，或遇到扫码、确认弹窗，停在可核实的状态；验证须由账号本人按微信提示完成。收到 `dialog_verified` 后，才可在微信提交本次排期。每张原草稿使用一个私有排期目录。如果提交中断或超时，先回查「待发表」，避免重试造成重复预约。
4. 提交后刷新「待发表」，读取记录中的时间、群发通知、标题和类型，运行 `schedule-review --phase queued`。只有读到匹配的「待发表」记录才报告预约成功。若列表隐藏了某项设置，需通过原稿详情补充核验；没有足够证据时只报告已核实的部分。

下例为合成的提交前观察值。回查待发表时将 `phase` 写为 `queued`，并记录页面实际显示的 `"wechat_status": "待发表"`。提交前的 `already_queued: false` 表示已在微信检查过同一稿件的排期。

```json
{
  "phase": "dialog",
  "account": "沐宸AI",
  "kind": "newspic",
  "title": "示例贴图",
  "mode": "scheduled",
  "timezone": "Asia/Shanghai",
  "beijing_time": "2030-06-10 20:00",
  "notify_followers": false,
  "already_queued": false
}
```

```sh
python3 scripts/mcai_wechat.py schedule-review --plan ./private/plan.json \
  --observed ./private/dialog.json --phase dialog --state ./private/one-draft
python3 scripts/mcai_wechat.py schedule-review --plan ./private/plan.json \
  --observed ./private/queue.json --phase queued --state ./private/one-draft
```

排期流程只需要微信原生后台来提交预约。命令本身只读写本地计划和回执，不发起微信写请求。隔离测试使用合成界面记录，真实预约需要用户明确指定目标稿件和设置。

参考 [微信发表设置说明](https://www.woshipm.com/operate/5905124.html) · [贴图定时发表演示](https://www.yeyulingfeng.com/a/1186229.html) · [微信发布草稿接口](https://developers.weixin.qq.com/doc/service/api/public/api_freepublish_submit.html)。
