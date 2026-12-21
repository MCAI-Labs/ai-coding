"""Offline contract tests. Substitute the draft API before any account access."""
from collections import Counter
import base64
from copy import deepcopy
from datetime import datetime, timedelta
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit

from mcai_wechat import main
from paper import Plan
from schedule import BEIJING, make_plan, record_review, review
from wechat import WeChat, WeChatError, save, verify, verify_existing


class Fake:
    def __init__(self):
        self.rows = {}
        self.calls = Counter()
        self.uncertain = None
        self.reject_read = False

    def list(self, offset):
        self.calls['list'] += 1
        items = [{'media_id': key, 'content': {'news_item': [value]}}
                 for key, value in self.rows.items()]
        return {'total_count': len(items), 'item': items[offset:offset+20]}

    def upload(self, data, mime, role):
        self.calls['upload'] += 1
        key = f'file-{self.calls["upload"]}'
        return key if role == 'material' else f'https://mmbiz.qpic.cn/sandbox/{key}/0?fmt=png'

    def add(self, article):
        self.calls['add'] += 1
        key = f'draft-{self.calls["add"]}'
        if self.uncertain != 'missing':
            row = deepcopy(article)
            if row['article_type'] == 'news':
                row['content'] = row['content'].replace('src=', 'data-src=').replace('?fmt=png', '?wx_fmt=png')
            self.rows[key] = row
        if self.uncertain:
            raise WeChatError('mock：网络中断')
        return key

    def get(self, key):
        self.calls['get'] += 1
        if self.reject_read:
            raise WeChatError('mock：读取暂不可用')
        return deepcopy(self.rows[key])


class Cases(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.state = self.root / 'state'
        # Tiny PNG with benign unused suffixes to make the three test files distinct.
        sample = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aY9sAAAAASUVORK5CYII=')
        for i in range(3):
            (self.root / f'{i}.png').write_bytes(sample + bytes([i]))
        self.api = Fake()

    def plan(self, kind, **changes):
        manifest = {'id': 'TEST-01', 'title': '离线验证', 'kind': kind}
        if kind == 'news':
            manifest.update(
                cover='0.png', avatar='1.png', source_url='https://example.org/',
                blocks=[{'type': 'emphasis', 'text': '测试双线强调'},
                        {'type': 'image', 'file': '2.png', 'caption': '验证图'}],
            )
        else:
            manifest.update(images=['0.png', '1.png', '2.png'], caption='TEST-01\n这是模拟贴图')
        manifest.update(changes)
        path = self.root / f'{kind}.json'
        path.write_text(json.dumps(manifest, ensure_ascii=False))
        return Plan(path)

    def test_both_types_and_repeat(self):
        for kind in ('news', 'newspic'):
            plan = self.plan(kind)
            self.assertIn('data:image/png;base64,', plan.preview())
            self.assertEqual(save(self.api, plan, self.state)['status'], 'saved')
            self.assertEqual(save(self.api, plan, self.state)['status'], 'reused')
            self.assertTrue(verify(self.api, plan, self.state)['checks']['image_order'])
        self.assertEqual(self.api.calls['add'], 2)
        self.assertEqual(self.api.calls['upload'], 6)

    def test_existing_remote_draft_performs_no_write(self):
        plan = self.plan('newspic')
        self.api.rows['existing'] = plan.payload(['x','y','z'])
        result = save(self.api, plan, self.state)
        self.assertEqual(result['status'], 'existing')
        self.assertNotIn('image_order', result['checks'])
        self.assertEqual(self.api.calls['upload'] + self.api.calls['add'], 0)

    def test_renamed_same_issue_blocks_creation(self):
        plan = self.plan('newspic')
        self.api.rows['other'] = dict(plan.payload(['x','y','z']), title='改过标题的原草稿')
        with self.assertRaisesRegex(ValueError, 'title'):
            save(self.api, plan, self.state)
        self.assertEqual(self.api.calls['upload'] + self.api.calls['add'], 0)

    def test_list_ambiguity_blocks_creation(self):
        plan = self.plan('newspic')
        for key in ('x', 'y'):
            self.api.rows[key] = plan.payload(['1','2','3'])
        with self.assertRaisesRegex(ValueError, '多份同名'):
            save(self.api, plan, self.state)
        self.assertEqual(self.api.calls['upload'] + self.api.calls['add'], 0)

    def test_submitted_but_response_lost(self):
        plan = self.plan('newspic')
        self.api.uncertain = 'created'
        with self.assertRaisesRegex(WeChatError, '网络中断'):
            save(self.api, plan, self.state)
        self.assertEqual(save(self.api, plan, self.state)['status'], 'reused')
        self.assertEqual(self.api.calls['add'], 1)

    def test_unresolved_submit_cannot_repeat(self):
        plan = self.plan('news')
        self.api.uncertain = 'missing'
        with self.assertRaises(WeChatError):
            save(self.api, plan, self.state)
        with self.assertRaisesRegex(ValueError, '停止重复创建'):
            save(self.api, plan, self.state)
        self.assertEqual(self.api.calls['add'], 1)

    def test_readback_failure_preserves_remote_receipt(self):
        plan = self.plan('news')
        self.api.reject_read = True
        with self.assertRaises(WeChatError):
            save(self.api, plan, self.state)
        self.api.reject_read = False
        self.assertEqual(verify(self.api, plan, self.state)['status'], 'verified')
        self.assertEqual(self.api.calls['add'], 1)

    def test_schedule_cli_uses_mock_drafts_and_local_review_only(self):
        future = (datetime.now(BEIJING) + timedelta(days=1)).strftime('%Y-%m-%d %H:%M')

        def cli(*args):
            with patch('sys.argv', ['mcai_wechat.py', *map(str, args)]), patch('sys.stdout', new_callable=StringIO) as out:
                main()
                return json.loads(out.getvalue())

        for kind, notify in [('news', 'off'), ('newspic', 'on')]:
            with self.subTest(kind=kind), patch('mcai_wechat.WeChat', return_value=self.api) as account:
                draft = self.plan(kind)
                manifest = self.root / f'{kind}.json'
                pending = self.root / f'{kind}-draft-only.json'
                plan = cli('schedule-plan', '--title', draft.title, '--kind', kind,
                           '--notify', notify, '--out', pending)
                self.assertEqual(plan['status'], 'draft_only')
                self.assertIn('beijing_time', plan['missing'])
                account.assert_not_called()

                saved = cli('save', manifest, '--state', self.state, '--confirmed-title', draft.title)
                self.assertEqual(saved['status'], 'saved')
                account.assert_called_once_with('mcai')
                calls_after_save = self.api.calls.copy()

                schedule_path = self.root / f'{kind}-confirmed.json'
                plan = cli('schedule-plan', '--title', draft.title, '--kind', kind, '--notify', notify,
                           '--beijing-time', future, '--confirmed', '--out', schedule_path)
                self.assertEqual(plan['timezone'], 'Asia/Shanghai')
                self.assertEqual(plan['beijing_time'], future)
                self.assertIs(plan['notify_followers'], notify == 'on')

                observed = {key: plan[key] for key in
                            ('account', 'title', 'kind', 'mode', 'timezone', 'beijing_time', 'notify_followers')}
                schedule_state = self.root / kind
                for phase, expected_status in [('dialog', 'dialog_verified'), ('queued', 'queued_verified')]:
                    path = self.root / f'{kind}-{phase}.json'
                    path.write_text(json.dumps(dict(observed, phase=phase, already_queued=False,
                                                    wechat_status='待发表')), encoding='utf-8')
                    result = cli('schedule-review', '--plan', schedule_path, '--observed', path,
                                 '--phase', phase, '--state', schedule_state)
                    self.assertEqual(result['status'], expected_status)
                self.assertEqual(self.api.calls, calls_after_save)
                self.assertTrue((schedule_state / '待发表回执.json').is_file())
        self.assertEqual(self.api.calls['add'], 2)
        self.assertEqual({row['article_type'] for row in self.api.rows.values()}, {'news', 'newspic'})

    def test_verify_existing_checks_article_layout_without_writes(self):
        plan = self.plan('news')
        baseline = plan.payload(['cover', 'https://mmbiz.qpic.cn/sandbox/avatar/0', 'https://mmbiz.qpic.cn/sandbox/chart/0'])
        receipt = {'media_id': 'known-news', 'title': plan.title}
        current = dict(baseline, url='https://example.org/temporary', content=baseline['content'].replace('src=', 'data-src='))
        self.api.rows['known-news'] = current
        result, output = verify_existing(self.api, receipt, baseline)
        self.assertTrue(result['checks']['layout'])
        self.assertTrue(result['checks']['source'])
        self.assertEqual(result['image_count'], 2)
        self.assertNotIn('url', output)
        self.assertEqual(self.api.calls, Counter(get=1))
        current['content'] = current['content'].replace('padding:22px 18px', 'padding:0')
        with self.assertRaisesRegex(ValueError, 'layout'):
            verify_existing(self.api, receipt, baseline)

    def test_verify_existing_reports_sticker_music_and_thumbnail_separately(self):
        plan = self.plan('newspic')
        baseline = dict(plan.payload(['cover', 'explain', 'data']), thumb_media_id='cover')
        receipt = {'media_id': 'known-sticker', 'title': plan.title, 'type': 'newspic'}
        music = ('<a class="js_plain-music_entry wx_plain-music_link" data-plain_music_id="1" '
                 'data-music_name="Song" data-singer="Artist">Song</a>')
        current = deepcopy(baseline)
        current.update(content=music + baseline['content'], thumb_media_id='generated-thumbnail')
        self.api.rows['known-sticker'] = current
        result, _ = verify_existing(self.api, receipt, baseline)
        self.assertEqual(result['music'], [{'title': 'Song', 'artist': 'Artist'}])
        self.assertTrue(result['thumbnail_changed'])
        self.assertTrue(result['checks']['image_order'])
        self.assertEqual(self.api.calls, Counter(get=1))
        current['image_info']['image_list'].reverse()
        with self.assertRaisesRegex(ValueError, 'image_order'):
            verify_existing(self.api, receipt, baseline)

    def test_image_order_tamper_detected(self):
        plan = self.plan('newspic')
        save(self.api, plan, self.state)
        self.api.rows['draft-1']['image_info']['image_list'].reverse()
        with self.assertRaisesRegex(ValueError, 'image_order'):
            verify(self.api, plan, self.state)

    def test_media_requires_three_distinct_images(self):
        with self.assertRaisesRegex(ValueError, '须各自不同'):
            self.plan('newspic', images=['0.png','1.png','1.png'])

    @patch('wechat.HTTPSConnection')
    @patch('wechat.keychain', return_value='synthetic-only')
    def test_http_contract_bytes_and_account_guard(self, credential, transport):
        connection = transport.return_value
        connection.getresponse.side_effect = [
            Mock(spec=['status','read'], status=200, read=Mock(return_value=json.dumps({'access_token':'fake'}).encode())),
            Mock(spec=['status','read'], status=200, read=Mock(return_value=json.dumps({'nickname':'沐宸AI'}, ensure_ascii=False).encode())),
            Mock(spec=['status','read'], status=200, read=Mock(return_value=b'{"media_id":"asset"}')),
            Mock(spec=['status','read'], status=200, read=Mock(return_value=b'{"media_id":"draft"}')),
        ]
        api = WeChat('demo')
        self.assertEqual(api.upload(b'PNG', 'image/png', 'material'), 'asset')
        self.assertEqual(api.add({'title':'草稿','article_type':'newspic'}), 'draft')
        requests = [record.args for record in connection.request.call_args_list]
        self.assertEqual([urlsplit(record[1]).path for record in requests],
                         ['/cgi-bin/stable_token','/cgi-bin/account/getaccountbasicinfo',
                          '/cgi-bin/material/add_material','/cgi-bin/draft/add'])
        self.assertTrue(all(record.args==('api.weixin.qq.com',) for record in transport.call_args_list))
        self.assertIn(b'name="media"', requests[2][2])
        self.assertEqual(parse_qs(urlsplit(requests[2][1]).query)['type'], ['image'])
        self.assertEqual(json.loads(requests[3][2])['articles'][0]['article_type'], 'newspic')


class Scheduling(unittest.TestCase):
    now = datetime(2030, 6, 8, 10, 0, tzinfo=BEIJING)
    date = '2030-06-10 20:00'

    def plan(self, kind='news', time=date, notify=False, confirmed=True):
        return make_plan('示例稿件', kind, time, notify, confirmed, self.now)

    def observed(self, plan, phase='dialog'):
        keys = ('account', 'title', 'kind', 'mode', 'timezone', 'beijing_time', 'notify_followers')
        return {**{k: plan[k] for k in keys}, 'phase': phase,
                'already_queued': False, 'wechat_status': '待发表'}

    def test_unconfirmed_settings_stay_draft_only(self):
        incomplete = [
            self.plan(time=None),
            self.plan(notify=None),
            self.plan(confirmed=False),
        ]
        for plan in incomplete:
            self.assertEqual(plan['status'], 'draft_only')
            with self.assertRaisesRegex(ValueError, '排期未确认'):
                review(plan, self.observed(plan), 'dialog', self.now)

    def test_invalid_or_expired_beijing_time_is_rejected(self):
        for invalid in ('2030-6-10 20:00', '2030-06-08 10:00', '2030-02-30 20:00',
                        '2030-06-10T20:00+08:00', '2030-06-10 20:00:00'):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.plan(time=invalid)
        future = self.plan()
        with self.assertRaisesRegex(ValueError, '确认时间已经过去'):
            review(future, self.observed(future), 'dialog', datetime(2030, 6, 11, tzinfo=BEIJING))

    def test_wechat_dialog_must_match_and_disallow_duplicates(self):
        for kind, notify in [('news', False), ('newspic', True), ('news', True), ('newspic', False)]:
            plan = self.plan(kind=kind, notify=notify)
            data = self.observed(plan)
            self.assertIs(review(plan, data, 'dialog', self.now)['notify_followers'], notify)
            for key, unexpected in [('account', '另一个账号'), ('title', '另一个稿件'),
                                    ('kind', 'newspic' if kind == 'news' else 'news'),
                                    ('mode', 'immediate'), ('timezone', 'UTC'),
                                    ('beijing_time', '2030-06-10 20:05'),
                                    ('notify_followers', not notify), ('notify_followers', None),
                                    ('already_queued', True)]:
                with self.subTest(kind=kind, key=key), self.assertRaises(ValueError):
                    review(plan, dict(data, **{key: unexpected}), 'dialog', self.now)

    def test_requires_native_pending_record_to_report_success(self):
        plan = self.plan(kind='newspic')
        with tempfile.TemporaryDirectory() as root:
            directory = Path(root)
            queued = self.observed(plan, 'queued')
            with self.assertRaisesRegex(ValueError, '缺少提交前'):
                record_review(plan, queued, 'queued', directory, self.now)
            self.assertEqual(record_review(plan, self.observed(plan), 'dialog', directory, self.now)['status'], 'dialog_verified')
            with self.assertRaisesRegex(ValueError, '避免重复提交'):
                record_review(plan, self.observed(plan), 'dialog', directory, self.now)
            with self.assertRaisesRegex(ValueError, '尚未显示待发表'):
                record_review(plan, dict(queued, wechat_status='草稿'), 'queued', directory, self.now)
            self.assertEqual(record_review(plan, queued, 'queued', directory, self.now)['status'], 'queued_verified')
            self.assertTrue((directory / '待发表回执.json').is_file())


if __name__ == '__main__':
    unittest.main()
