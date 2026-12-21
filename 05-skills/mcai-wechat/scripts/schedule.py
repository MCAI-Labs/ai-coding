"""Validate a Beijing-time schedule and the native WeChat UI handoff."""
from datetime import datetime, timedelta, timezone
import json
import re

from paper import BRAND, require


BEIJING = timezone(timedelta(hours=8), '北京时间')
CLOCK = '%Y-%m-%d %H:%M'


def beijing(value):
    require(isinstance(value, str) and re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}', value),
            '北京时间格式应为 YYYY-MM-DD HH:MM')
    return datetime.strptime(value, CLOCK).replace(tzinfo=BEIJING)


def make_plan(title, kind, time, notify, confirmed, now=None):
    require(isinstance(title, str) and title.strip(), '需提供原草稿的准确标题')
    require(kind in ('news', 'newspic'), '稿件类型须为 news 或 newspic')
    require(notify is None or type(notify) is bool, '群发通知须明确为开启或关闭')
    if time is not None:
        planned = beijing(time)
        current = now if now is not None else datetime.now(BEIJING)
        require(planned > current, '定时发表必须使用未来的北京时间')
    missing = []
    if not time:
        missing.append('beijing_time')
    if notify is None:
        missing.append('notify_followers')
    if not confirmed:
        missing.append('confirmation')
    return {
        'status': 'draft_only' if missing else 'ready_for_wechat',
        'account': BRAND,
        'title': title,
        'kind': kind,
        'mode': 'scheduled',
        'timezone': 'Asia/Shanghai',
        'beijing_time': time,
        'notify_followers': notify,
        'missing': missing,
    }


def review(plan, observed, phase, now=None):
    require(phase in ('dialog', 'queued'), '只能核对提交弹窗或待发表记录')
    require(isinstance(plan, dict) and isinstance(observed, dict), '排期和观察记录须为 JSON 对象')
    require(plan.get('status') == 'ready_for_wechat' and not plan.get('missing'),
            '排期未确认，停在草稿')
    require(plan.get('mode') == 'scheduled' and plan.get('timezone') == 'Asia/Shanghai',
            '当前计划不是北京时间定时发表')
    require(plan.get('account') == BRAND and plan.get('kind') in ('news', 'newspic')
            and isinstance(plan.get('title'), str) and plan['title'].strip(), '计划中账号或稿件身份有误')
    require(type(plan.get('notify_followers')) is bool, '群发通知尚未确认')
    planned = beijing(plan.get('beijing_time'))
    current = now if now is not None else datetime.now(BEIJING)
    if phase == 'dialog':
        require(planned > current, '确认时间已经过去，停在草稿')
    require(observed.get('phase') == phase, '微信界面记录阶段不符')
    fields = ('account', 'title', 'kind', 'mode', 'timezone', 'beijing_time')
    for field in fields:
        require(observed.get(field) == plan.get(field), f'微信界面显示的 {field} 与计划不符')
    require(type(observed.get('notify_followers')) is bool
            and observed['notify_followers'] == plan['notify_followers'],
            '微信界面群发通知未显示或与计划不符')
    if phase == 'dialog':
        require(observed.get('already_queued') is False, '待发表记录未核对清楚或已有排期')
    else:
        require(observed.get('wechat_status') == '待发表', '微信尚未显示待发表状态')
    return {key: plan[key] for key in fields + ('notify_followers',)}


def write_json(path, data):
    with path.open('x', encoding='utf-8') as destination:
        json.dump(data, destination, ensure_ascii=False, indent=2)
        destination.write('\n')


def record_review(plan, observed, phase, directory, now=None):
    checked = review(plan, observed, phase, now)
    if phase == 'dialog':
        # One private directory per draft. An exclusive marker survives an uncertain submit.
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        try:
            write_json(directory / '提交待核验.json', checked)
        except FileExistsError:
            raise ValueError('本稿已有本地提交待核验记录。先在微信待发表列表核对，避免重复提交。') from None
        return {'status': 'dialog_verified', **checked}
    marker = directory / '提交待核验.json'
    require(marker.is_file(), '缺少提交前核对记录')
    require(json.loads(marker.read_text(encoding='utf-8')) == checked, '待发表记录与提交前核对不一致')
    confirmed = directory / '待发表回执.json'
    if confirmed.exists():
        require(json.loads(confirmed.read_text(encoding='utf-8')) == checked, '已有不同的待发表回执')
    else:
        write_json(confirmed, checked)
    return {'status': 'queued_verified', **checked}
