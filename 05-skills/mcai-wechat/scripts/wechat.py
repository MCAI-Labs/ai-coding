"""Official WeChat draft operations. No publication or broadcast endpoints."""
from contextlib import contextmanager
import fcntl
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import urlencode, urlsplit
from uuid import uuid4

from paper import BRAND, Inspection, require, title_key


class WeChatError(Exception):
    pass


def keychain(alias, key):
    result = subprocess.run(
        ['/usr/bin/security', 'find-generic-password', '-a', alias,
         '-s', f'motepress.wechat.{key}', '-w'],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=15,
    )
    if result.returncode or not result.stdout.strip():
        raise WeChatError(f'钥匙串条目 {key} 不可读')
    return result.stdout.decode().strip()


def cdn_key(value):
    url = urlsplit(value)
    host = url.hostname or ''
    require(url.scheme in ('http', 'https') and host.endswith(('.qpic.cn', '.qlogo.cn'))
            and url.path and not (url.username or url.password), '微信返回了未预期的图片地址')
    return (host, re.sub(r'/\d+/?$', '', url.path))


class WeChat:
    def __init__(self, alias):
        require(re.fullmatch('[A-Za-z0-9_-]{1,64}', alias), '钥匙串账号别名格式无效')
        self.token = None
        result = self.request('stable_token', {
            'grant_type': 'client_credential',
            'appid': keychain(alias, 'appid'),
            'secret': keychain(alias, 'secret'),
            'force_refresh': False,
        })
        self.token = result.get('access_token')
        require(isinstance(self.token, str) and self.token, '微信未返回访问令牌')
        info = self.request('account/getaccountbasicinfo')
        nick = info.get('nickname') or info.get('nick_name') or info.get('NickName')
        if isinstance(nick, dict):
            nick = nick.get('nickname') or nick.get('nick_name')
        require(isinstance(nick, str) and ''.join(nick.split()) == BRAND, '公众号身份未确认，停止草稿操作')

    def request(self, route, payload=None, file=None, **query):
        if self.token:
            query['access_token'] = self.token
        path = '/cgi-bin/' + route + ('?' + urlencode(query) if query else '')
        data, headers = None, {}
        if file:
            binary, mime = file
            boundary = uuid4().hex
            filename = 'asset.png' if mime == 'image/png' else 'asset.jpg'
            prefix = (f'--{boundary}\r\nContent-Disposition: form-data; name="media"; filename="{filename}"\r\n'
                      f'Content-Type: {mime}\r\n\r\n')
            data = prefix.encode() + binary + f'\r\n--{boundary}--\r\n'.encode()
            headers['Content-Type'] = f'multipart/form-data; boundary={boundary}'
        elif payload is not None:
            data = json.dumps(payload, ensure_ascii=False).encode()
            headers['Content-Type'] = 'application/json'
        connection = HTTPSConnection('api.weixin.qq.com', timeout=25)
        try:
            connection.request('POST' if data is not None else 'GET', path, data, headers)
            response = connection.getresponse()
            raw, status = response.read(), response.status
        except OSError:
            raise WeChatError(f'{route} 请求失败，远端结果待核对') from None
        finally:
            connection.close()
        if status != 200:
            raise WeChatError(f'{route} HTTP {status}')
        try:
            info = json.loads(raw)
        except ValueError:
            raise WeChatError(f'{route} 响应无法解析') from None
        if not isinstance(info, dict):
            raise WeChatError(f'{route} 响应格式异常')
        code = info.get('errcode', 0)
        if code:
            marker = code if isinstance(code, int) else '格式异常'
            raise WeChatError(f'{route} 微信错误码 {marker}')
        return info

    def list(self, offset):
        return self.request('draft/batchget', {'offset': offset, 'count': 20, 'no_content': 0})

    def get(self, media):
        result = self.request('draft/get', {'media_id': media})
        items = result.get('news_item', [])
        require(isinstance(items, list) and len(items) == 1, '草稿回读未找到唯一的单篇稿件')
        return items[0]

    def upload(self, data, mime, role):
        if role == 'material':
            result = self.request('material/add_material', file=(data, mime), type='image')
            value = result.get('media_id')
        else:
            result = self.request('media/uploadimg', file=(data, mime))
            value = result.get('url')
            require(isinstance(value, str), '微信未返回图片地址')
            cdn_key(value)
        require(isinstance(value, str) and value, '微信未返回图片素材标识')
        return value

    def add(self, article):
        result = self.request('draft/add', {'articles': [article]})
        media = result.get('media_id')
        require(isinstance(media, str) and media, '微信未返回草稿标识')
        return media


def kind_of(article):
    return article.get('article_type') or ('newspic' if article.get('image_info') else 'news')


def sticker_ids(article):
    return [entry.get('image_media_id') for entry in article.get('image_info', {}).get('image_list', [])]


def matching(api, plan):
    found, offset = [], 0
    while offset <= 4000:
        page = api.list(offset)
        items, total = page.get('item', []), page.get('total_count')
        require(isinstance(items, list) and isinstance(total, int) and total >= 0, '草稿列表不完整，停止写入')
        for group in items:
            for article in group.get('content', {}).get('news_item', []):
                same_title = title_key(article.get('title', '')) == title_key(plan.title)
                body = article.get('content', '')
                issue = re.escape(plan.issue)
                if plan.kind == 'news':
                    same_issue = re.search(r'沐宸AI\s*<span[^>]*>\s*' + issue + r'\s*</span>',
                                           body, re.IGNORECASE)
                else:
                    same_issue = re.search(r'(?m)^\s*' + issue + r'\s*(?:[·｜|]|$)',
                                           body.replace('<br>', '\n'), re.IGNORECASE)
                if kind_of(article) == plan.kind and (same_title or same_issue):
                    require(isinstance(group.get('media_id'), str) and group['media_id'], '同名草稿缺少标识')
                    found.append(group['media_id'])
        offset += len(items)
        if offset >= total:
            require(len(found) <= 1, '微信存在多份同名同类型草稿，停止写入')
            return found[0] if found else None
        require(items, '草稿列表分页中断，停止写入')
    raise ValueError('草稿列表超出本次可完整核对的范围')


def inspection(article, plan, uploaded=None):
    fields = {}
    fields['title'] = article.get('title') == plan.title
    fields['kind'] = kind_of(article) == plan.kind
    current = Inspection(article.get('content', ''))
    if plan.kind == 'news':
        expected = Inspection(plan.body)
        fields['text'] = current.compact_text() == expected.compact_text()
        fields['author'] = article.get('author') == plan.author
        fields['source'] = article.get('content_source_url') == plan.source
        fields['image_count'] = len(current.images) == len(expected.images)
        if plan.summary:
            fields['summary'] = article.get('digest') == plan.summary
        if uploaded and fields['image_count']:
            inline = [value for value, asset in zip(uploaded, plan.assets) if asset[2] == 'inline']
            actual = [img.get('data-src') or img.get('src') or '' for img in current.images]
            fields['image_order'] = [cdn_key(url) for url in actual] == [cdn_key(url) for url in inline]
            fields['cover'] = article.get('thumb_media_id') == uploaded[plan.cover]
    else:
        fields['caption'] = current.compact_text() == Inspection(plan.body).compact_text()
        remote = sticker_ids(article)
        fields['image_count'] = len(remote) == 3
        if uploaded:
            fields['image_order'] = remote == uploaded
            fields['cover'] = bool(remote) and remote[0] == uploaded[0]
    return fields


def record_result(api, media, plan, receipt):
    fields = inspection(api.get(media), plan, receipt['uploaded'] if receipt else None)
    require(all(fields.values()), '草稿回读有差异：' + '、'.join(k for k, value in fields.items() if not value))
    return fields


@contextmanager
def state_lock(directory, plan):
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    stem = f'{plan.issue.lower()}-{plan.kind}'
    with (directory / (stem + '.lock')).open('a') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield directory / (stem + '.json')


def write_state(path, record):
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                     prefix='.receipt-', delete=False) as handle:
        stage = Path(handle.name)
        try:
            json.dump(record, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
            stage.replace(path)
            directory_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        finally:
            stage.unlink(missing_ok=True)


def load_state(path, plan):
    if not path.exists():
        return None
    current = json.loads(path.read_text(encoding='utf-8'))
    require(current.get('fingerprint') == plan.fingerprint, '同编号已有不同版本回执，停止写入')
    require(current.get('phase') in ('upload', 'pending', 'saved', 'verified')
            and isinstance(current.get('uploaded'), list)
            and len(current['uploaded']) <= len(plan.assets), '草稿回执格式无效')
    if current['phase'] != 'upload':
        require(len(current['uploaded']) == len(plan.assets), '草稿回执缺少已上传素材')
    if current['phase'] in ('saved', 'verified'):
        require(isinstance(current.get('media'), str) and current['media'], '草稿回执缺少标识')
    return current


def find_existing(api, plan, state):
    media = matching(api, plan)
    if state and state.get('media'):
        require(not media or media == state['media'], '草稿列表与本地回执指向不同稿件')
        return state['media']
    return media


def verify(api, plan, directory):
    path = directory / f'{plan.issue.lower()}-{plan.kind}.json'
    state = load_state(path, plan)
    media = find_existing(api, plan, state)
    require(media, '没有找到可回读的同标题同类型草稿')
    proof = state if state and state['phase'] != 'upload' else None
    return {'status': 'verified' if proof else 'existing', 'checks': record_result(api, media, plan, proof)}


def crop_layout(article):
    return {
        entry['ratio']: tuple(round(float(entry[key]), 6) for key in ('x1', 'y1', 'x2', 'y2'))
        for entry in article.get('cover_info', {}).get('crop_percent_list', [])
    }


def verify_existing(api, receipt, baseline):
    """Read a known draft using its existing receipt and approved raw readback."""
    media = receipt.get('media_id')
    kind = kind_of(baseline)
    require(isinstance(media, str) and media.strip(), '回执缺少草稿标识')
    require(kind in ('news', 'newspic') and receipt.get('kind', receipt.get('type', kind)) == kind,
            '回执的草稿类型与基准不符')
    title = baseline.get('title')
    require(isinstance(title, str) and title and receipt.get('title') == title,
            '回执的标题与基准不符')
    actual = api.get(media)
    expected_body = Inspection(baseline['content'])
    actual_body = Inspection(actual['content'])
    checks = {
        'kind': kind_of(actual) == kind,
        'title': actual.get('title') == title,
        'text': actual_body.compact_text() == expected_body.compact_text(),
        'cover_crop': crop_layout(actual) == crop_layout(baseline),
    }
    if kind == 'news':
        old_images = [cdn_key(img.get('data-src') or img.get('src') or '') for img in expected_body.images]
        new_images = [cdn_key(img.get('data-src') or img.get('src') or '') for img in actual_body.images]
        image_count = len(new_images)
        checks.update(
            layout=actual_body.layout == expected_body.layout,
            image_order=new_images == old_images,
            cover=bool(baseline.get('thumb_media_id')) and actual.get('thumb_media_id') == baseline['thumb_media_id'],
            author=actual.get('author') == baseline.get('author'),
            source=(actual.get('content_source_url') or '') == (baseline.get('content_source_url') or ''),
        )
    else:
        old_images, new_images = sticker_ids(baseline), sticker_ids(actual)
        image_count = len(new_images)
        checks.update(
            image_order=len(new_images) == 3 and all(new_images) and new_images == old_images,
            cover=bool(new_images and old_images) and new_images[0] == old_images[0],
        )
    require(all(checks.values()), '草稿回读有差异：' + '、'.join(k for k, value in checks.items() if not value))
    result = {'status': 'verified', 'kind': kind, 'title': title, 'image_count': image_count, 'checks': checks}
    if kind == 'newspic':
        result['music'] = actual_body.music
        result['music_changed'] = actual_body.music != expected_body.music
        result['thumbnail_changed'] = actual.get('thumb_media_id') != baseline.get('thumb_media_id')
    return result, {key: value for key, value in actual.items() if key != 'url'}


def save(api, plan, directory):
    with state_lock(directory, plan) as path:
        state = load_state(path, plan)
        media = find_existing(api, plan, state)
        if media:
            proof = state if state and state['phase'] != 'upload' else None
            checked = record_result(api, media, plan, proof)
            if proof:
                write_state(path, dict(state, phase='verified', media=media))
            return {'status': 'reused' if proof else 'existing', 'checks': checked}
        require(not state or state['phase'] == 'upload', '已有一次提交记录但回读未找到草稿，停止重复创建')
        if not state:
            state = {'phase': 'upload', 'fingerprint': plan.fingerprint, 'uploaded': []}
            write_state(path, state)
        for data, mime, role in plan.assets[len(state['uploaded']):]:
            state['uploaded'].append(api.upload(data, mime, role))
            write_state(path, state)
        require(not matching(api, plan), '上传期间发现同名草稿，停止重复创建')
        state['phase'] = 'pending'
        write_state(path, state)
        state['media'] = api.add(plan.payload(state['uploaded']))
        state['phase'] = 'saved'
        write_state(path, state)
        checked = record_result(api, state['media'], plan, state)
        write_state(path, dict(state, phase='verified'))
        return {'status': 'saved', 'checks': checked}
