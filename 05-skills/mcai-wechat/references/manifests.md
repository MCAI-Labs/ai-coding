# 稿件清单和草稿用法

清单为 UTF-8 JSON，素材路径相对于清单。可以从已批准的 Markdown 文稿提取标题、署名、段落、图注与原文地址，保持文字和图片顺序。文章和贴图可共享稿件编号，分别写两个清单。

## 纸上来信文章

以下为合成示例。段落按出现顺序排列。支持正文 `text`、强调 `emphasis`、章节 `heading`、图片 `image`、引语 `quote` 和链接 `link`。章节可加小图标 `icon`。链接同时保留标签和正文里的可复制地址。

```json
{
  "id": "DEMO-001",
  "kind": "news",
  "title": "同一行像素，怎样分批？",
  "author": "皮哥",
  "bio": "AI 编程 · Rust · 智能硬件",
  "cover": "cover.png",
  "source_url": "https://www.mcai-labs.com/",
  "summary": "从一行像素的拆分开始。",
  "blocks": [
    {"type": "text", "text": "把一行像素拆成几批写。"},
    {"type": "emphasis", "text": "一帧要写几次？"},
    {"type": "image", "file": "chart.png", "alt": "分批示意图", "caption": "图 01　分批示意"},
    {"type": "heading", "marker": "一", "text": "动手实验", "icon": "question.png"},
    {"type": "quote", "text": "实机帧率和功耗待测。"},
    {"type": "link", "text": "配套教程", "url": "https://www.mcai-labs.com/"}
  ]
}
```

`avatar` 为可选圆形署名图，`bio`、`summary` 也可省略。正文图支持 PNG/JPEG，单张最多 1,000,000 字节，微信永久封面最多 2,000,000 字节。大图可在预览前生成副本，保留原件。

## 三图贴图

```json
{
  "id": "DEMO-001",
  "kind": "newspic",
  "title": "同一行像素，怎样分批？",
  "caption": "先解释分批，再展示本机模拟结果。\n\nDEMO-001 · 沐宸AI",
  "images": ["01-竖版封面.png", "02-示意图.png", "03-实验结果.png"]
}
```

三张图必须不同，顺序为首图、解释图、结果图。接口使用永久图片素材 ID。保留原图比例，竖版首图把标题放在上半部，兼顾常见缩略图裁切。

## 运行

需要预约发表时，按 [微信原生排期流程](scheduling.md) 确认北京时间和群发通知。

```sh
python3 scripts/mcai_wechat.py preview /path/to/article.json --out /path/to/new-preview.html
python3 scripts/mcai_wechat.py verify /path/to/article.json --state /path/to/private-receipts
python3 scripts/mcai_wechat.py save /path/to/article.json --state /path/to/private-receipts --confirmed-title '同一行像素，怎样分批？'
```

`preview` 不连网，文件可直接打开。宽度建议检查 360、390、430 px 的浅色、深色显示和文字裁切。回读检查微信返回的标识、内容、封面和媒体顺序，不能替代微信客户端视觉预览。

`verify` 和 `save` 使用本机已有两项 macOS 钥匙串配置 `motepress.wechat.appid`、`motepress.wechat.secret`。名字沿用原配置，仅由系统钥匙串读取，不调用 MotePress。默认账号别名 `mcai`，可使用 `--account` 指定其他别名，接口仍核对公众号名称。密钥和令牌不写到命令参数、回执或日志。

同一稿件始终复用同一个 `--state` 私有目录。工具按编号和类型落盘并加锁，检查同标题同类型的微信草稿。原有同名文章和贴图可并存。需要重新选题或编辑原草稿时先确认对象，安全流程不通过创建第二份替代原稿。回读若返回 `existing`，表示只读核对了文字、账号和图片数量；带本次素材回执的 `saved`、`reused`、`verified` 还能核对图片身份。网络错误发生在提交之后时，原回执留在 `pending`，下次只核对已有草稿；若仍无法确定，需到微信草稿箱核实。多个设备应避免同时操作同一稿件。

已有草稿使用私有的原草稿回执（包含 `media_id`、`title`）和经确认的 `draft/get` 单篇回读 JSON 比对，无需重新生成清单或上传素材。

```sh
python3 scripts/mcai_wechat.py verify-existing --receipt /path/to/receipt.json --baseline /path/to/article-readback.json
```

可加 `--out` 导出不含草稿临时预览链接的私有副本。文章比对正文排版、图片顺序、署名、封面和「阅读原文」地址。贴图比对短文案、三图素材顺序和封面裁切，单独报告微信音乐卡片与缩略图素材是否变化。「内容链接」属于贴图编辑器设置，图片消息的草稿回读没有该字段。

接口参考：[新增草稿](https://developers.weixin.qq.com/doc/subscription/api/draftbox/draftmanage/api_draft_add.html) · [获取草稿](https://developers.weixin.qq.com/doc/subscription/api/draftbox/draftmanage/api_getdraft.html) · [获取草稿列表](https://developers.weixin.qq.com/doc/subscription/api/draftbox/draftmanage/api_draft_batchget.html)。
