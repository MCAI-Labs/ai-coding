"""Validate a local manuscript manifest and render a mobile preview."""
import base64
import hashlib
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


BRAND = "沐宸AI"
PARAGRAPH = 'margin:0 0 20px;line-height:2;letter-spacing:.32px;overflow-wrap:anywhere'
RULED = 'margin:25px 0;padding:12px 0;border-top:1px solid #a04b32;border-bottom:1px solid #a04b32'
PAPER = 'background:#fffaf1;color:#513a2b;font-family:Songti SC,STSong,SimSun,serif;font-size:17px;line-height:2;padding:22px 18px;overflow-wrap:anywhere'
PHOTO = 'width:100%;height:auto;display:block;border-radius:7px'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def title_key(value):
    return re.sub(r'[\s，,。！？?!：:、]+', '', value).casefold()


def https_url(value):
    require(isinstance(value, str) and not any(c.isspace() for c in value), '链接格式不正确')
    parts = urlsplit(value)
    require(parts.scheme == 'https' and parts.hostname and not parts.username
            and not parts.password, '链接必须为无凭据的 HTTPS 地址')
    return value


def label(value, length, name):
    require(isinstance(value, str) and 0 < len(value.strip()) <= length, f'{name}为空或过长')
    require('{{asset:' not in value, f'{name}包含图片占位符')
    return value.strip()


def optional(value, length, name):
    return label(value, length, name) if value else ''


def media_file(root, name, limit):
    require(isinstance(name, str) and name, '缺少本地图片路径')
    path = (root / name).resolve()
    require(path.is_file() and 0 < path.stat().st_size <= limit, '图片缺失或超过大小限制')
    data = path.read_bytes()
    if data.startswith(b'\x89PNG\r\n\x1a\n') and data[12:16] == b'IHDR':
        mime = 'image/png'
    elif data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'):
        mime = 'image/jpeg'
    else:
        raise ValueError('图片只接受 PNG 或 JPEG')
    return data, mime


class Inspection(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.words = []
        self.images = []
        self.layout = []
        self.music = []
        self.in_music = False
        self.feed(source)

    def handle_data(self, data):
        if not self.in_music:
            self.words.append(data)

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if tag == 'img':
            self.images.append(props)
        if tag == 'a' and 'js_plain-music_entry' in (props.get('class') or '').split():
            title, artist = props.get('data-music_name'), props.get('data-singer')
            if props.get('data-plain_music_id') and title and artist:
                self.music.append({'title': title, 'artist': artist})
                self.in_music = True
        style = [
            (key, value.rstrip(';').strip() if key == 'style' else value)
            for key, value in attrs
            if value is not None and key in ('style', 'width', 'height', 'class', 'href', 'align')
        ]
        self.layout.append((tag, tuple(sorted(style))))

    def handle_endtag(self, tag):
        if tag == 'a':
            self.in_music = False
        self.layout.append((tag,))

    def compact_text(self):
        return ''.join(''.join(self.words).split())


class Plan:
    def __init__(self, path):
        spec = json.loads(path.read_text(encoding='utf-8'))
        require(isinstance(spec, dict), '稿件清单必须为 JSON 对象')
        self.root = path.parent
        self.assets = []
        self.kind = spec.get('kind')
        require(self.kind in ('news', 'newspic'), 'kind 必须为 news 或 newspic')
        self.issue = label(spec.get('id'), 48, '稿件编号')
        require(re.fullmatch('[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*', self.issue), '编号仅接受字母、数字和连字符')
        self.title = label(spec.get('title'), 32, '标题')
        require(title_key(self.title), '标题须包含可识别的文字')
        self.author = label(spec.get('author', '皮哥'), 16, '作者')
        if self.kind == 'news':
            self.source = https_url(spec['source_url'])
            require(len(self.source.encode()) <= 1024, '原文地址超过 1 KB')
            self.summary = optional(spec.get('summary'), 128, '摘要')
            self.cover = self.asset(spec['cover'], 'material', 2_000_000)
            self.body = self.article(spec)
        else:
            self.body = label(spec.get('caption'), 1000, '短文案')
            require(len(self.body.encode()) <= 2048, '贴图文案超过 2 KB')
            pictures = spec.get('images')
            require(isinstance(pictures, list) and len(pictures) == 3, '三图贴图必须按顺序给出三张图片')
            for path in pictures:
                self.asset(path, 'material', 2_000_000)
        digests = [hashlib.sha256(data).hexdigest() for data, _, _ in self.assets]
        if self.kind == 'newspic':
            require(len(set(digests)) == 3, '三张贴图图片须各自不同')
        self.fingerprint = hashlib.sha256(
            json.dumps([spec, digests], sort_keys=True, ensure_ascii=False).encode()
        ).hexdigest()

    def asset(self, file, role, limit):
        data, mime = media_file(self.root, file, limit)
        index = len(self.assets)
        self.assets.append((data, mime, role))
        return index

    def img(self, file, alt='', style=PHOTO):
        index = self.asset(file, 'inline', 1_000_000)
        return f'<img src="{{{{asset:{index}}}}}" alt="{escape(alt)}" style="{style}">'

    def article(self, spec):
        heading = f'{BRAND}<span style="display:inline-block;font-size:12px;font-weight:normal;margin-left:10px">{escape(self.issue)}</span>'
        bio = escape(optional(spec.get('bio'), 100, '署名简介'))
        detail = f'<section style="font-size:13px;line-height:1.65;margin-top:3px">{bio}</section>' if bio else ''
        portrait = ''
        if spec.get('avatar'):
            img = self.img(spec['avatar'], self.author,
                           'display:block;width:48px;height:48px;border-radius:50%;object-fit:cover;margin:0')
            portrait = f'<section style="width:48px;flex:0 0 48px;margin-right:13px">{img}</section>'
        byline = (
            '<section style="display:flex;align-items:center;border-top:1px solid #b89977;'
            'border-bottom:1px solid #ddcbb5;padding:16px 0;margin:0 0 22px">'
            f'{portrait}<section style="min-width:0;flex:1"><section style="font-size:17px;'
            f'line-height:1.5;font-weight:bold">{heading}</section>{detail}</section></section>'
        )
        blocks = spec.get('blocks')
        require(isinstance(blocks, list) and blocks, '文章必须有正文段落')
        sections = [self.block(block) for block in blocks]
        signature = (
            f'<section style="text-align:center;font-size:14px"><p style="{RULED}"><strong style="color:inherit">'
            f'{escape(self.author)} · {BRAND}</strong></p><p style="{PARAGRAPH}">从一行提示词，到一块智慧屏。</p></section>'
        )
        content = f'<section style="{PAPER}">{byline}' + '\n'.join(sections) + signature + '</section>'
        require(len(content) < 20_000 and len(content.encode()) < 1_000_000, '正文超过草稿接口限制')
        return content

    def block(self, block):
        require(isinstance(block, dict), '正文段落须为对象')
        kind = block.get('type', 'text')
        if kind == 'image':
            img = self.img(block['file'], optional(block.get('alt'), 300, '图片替代文字'))
            caption = escape(optional(block.get('caption'), 300, '图注'))
            aside = f'<span style="display:block;font-size:12px;line-height:1.65;text-align:center;margin-top:8px">{caption}</span>' if caption else ''
            return f'<p style="{PARAGRAPH}">{img}{aside}</p>'
        text = escape(label(block.get('text'), 5000, '正文文字')).replace('\n', '<br>')
        if kind == 'text':
            return f'<p style="{PARAGRAPH}">{text}</p>'
        if kind == 'emphasis':
            return f'<p style="{RULED}"><strong style="color:inherit">{text}</strong></p>'
        if kind == 'quote':
            return f'<blockquote style="background:#f2e7d6;padding:14px 16px;margin:22px 0;text-align:center;border-top:1px solid #caa581;border-bottom:1px solid #caa581">{text}</blockquote>'
        if kind == 'heading':
            icon = ''
            if block.get('icon'):
                icon = self.img(block['icon'], '', 'width:31px;height:31px;vertical-align:middle;margin-right:7px')
            marker = escape(optional(block.get('marker'), 12, '章节标记'))
            line = f'<section style="font-size:13px;letter-spacing:4px">—　{marker}　—</section>' if marker else ''
            return f'<section style="margin:40px 0 22px;text-align:center">{line}<section style="font-size:21px;line-height:1.55;font-weight:bold;margin-top:6px">{icon}{text}</section></section>'
        if kind == 'link':
            url = escape(https_url(block.get('url')))
            return f'<p style="{PARAGRAPH}"><a style="color:inherit;text-decoration:underline" href="{url}">{text}</a><br><span style="font-size:14px;word-break:break-all">{url}</span></p>'
        raise ValueError(f'不支持的正文段落类型：{kind}')

    def inline(self, urls):
        def replace(match):
            return escape(urls[int(match[1])], quote=True)
        return re.sub(r'\{\{asset:(\d+)\}\}', replace, self.body)

    def payload(self, uploaded):
        article = {'article_type': self.kind, 'title': self.title}
        if self.kind == 'news':
            article.update(author=self.author, digest=self.summary, show_cover_pic=0,
                           content=self.inline(uploaded), thumb_media_id=uploaded[self.cover],
                           content_source_url=self.source)
        else:
            article.update(content=self.body, image_info={'image_list': [
                {'image_media_id': item} for item in uploaded
            ]})
        return article

    def preview(self):
        local = [f'data:{mime};base64,' + base64.b64encode(data).decode('ascii')
                 for data, mime, _ in self.assets]
        if self.kind == 'news':
            body = (f'<p class="author">{escape(self.author)}　{BRAND}</p>{self.inline(local)}'
                    f'<footer><a href="{escape(self.source)}">阅读原文</a></footer>'
                    f'<details><summary>查看分享封面</summary><img src="{local[self.cover]}" alt="分享封面"></details>')
        else:
            slides = ''.join(f'<figure><img alt="第 {i} 张贴图" src="{url}"></figure>'
                             for i, url in enumerate(local, 1))
            body = f'<div class="slides" aria-label="三图贴图">{slides}</div><p class="caption">{escape(self.body)}</p>'
        return f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:">
<title>{escape(self.title)} · 本地草稿预览</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;color:#202124;background:#fff;font:16px/1.55 system-ui,sans-serif}}
main{{max-width:430px;margin:auto;padding:20px}}h1{{font-size:22px;line-height:1.4;margin:0 0 12px}}
.author{{font-size:15px;color:#5e6b79;margin:0 0 22px}}footer,details{{margin-top:18px}}
img{{max-width:100%}}.slides{{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x mandatory}}
figure{{flex:0 0 100%;margin:0;scroll-snap-align:start}}figure img{{width:100%;height:auto;display:block}}
.caption{{white-space:pre-wrap}}@media(prefers-color-scheme:dark){{body{{background:#191919;color:#eee}}
main>section{{background:#212121!important;color:#ead8c8!important}}main blockquote{{background:#342d29!important}}
.author,a{{color:#a8c5df}}}}
</style><main><h1>{escape(self.title)}</h1>{body}</main></html>'''
