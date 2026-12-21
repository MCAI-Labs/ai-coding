"""Command line interface for the 沐宸AI WeChat draft skill."""
import argparse
import json
import os
from pathlib import Path
import subprocess

from paper import Plan, require
from schedule import make_plan, record_review, write_json
from wechat import WeChat, WeChatError, save, verify, verify_existing


def args_for():
    parser = argparse.ArgumentParser(description='沐宸AI 微信文章和三图贴图草稿')
    commands = parser.add_subparsers(dest='command', required=True)
    schedule = commands.add_parser('schedule-plan', help='生成仅存本地的北京时间排期计划')
    schedule.add_argument('--title', required=True, help='原草稿准确标题')
    schedule.add_argument('--kind', choices=('news', 'newspic'), required=True)
    schedule.add_argument('--beijing-time', help='YYYY-MM-DD HH:MM，北京时间')
    schedule.add_argument('--notify', choices=('on', 'off'), help='群发通知开关')
    schedule.add_argument('--confirmed', action='store_true', help='用户已确认时间和群发通知设置')
    schedule.add_argument('--out', type=Path, required=True)
    review = commands.add_parser('schedule-review', help='核对实际微信界面并保存私有排期回执')
    review.add_argument('--plan', type=Path, required=True)
    review.add_argument('--observed', type=Path, required=True, help='从微信界面读取的实际设置')
    review.add_argument('--phase', choices=('dialog', 'queued'), required=True)
    review.add_argument('--state', type=Path, required=True, help='同一张草稿复用的私有排期目录')
    preview = commands.add_parser('preview', help='离线生成手机 HTML 预览')
    preview.add_argument('manifest', type=Path)
    preview.add_argument('--out', type=Path, required=True)
    check = commands.add_parser('verify', help='只读回查微信草稿')
    existing = commands.add_parser('verify-existing', help='按已有草稿回执和原始回读基准只读比对')
    existing.add_argument('--receipt', type=Path, required=True)
    existing.add_argument('--baseline', type=Path, required=True)
    existing.add_argument('--account', default='mcai', help='macOS 钥匙串账号别名')
    existing.add_argument('--out', type=Path, help='可选，写入一份不含草稿临时预览链接的私有回读')
    submit = commands.add_parser('save', help='保存或核对已有草稿')
    for command in (check, submit):
        command.add_argument('manifest', type=Path)
        command.add_argument('--account', default='mcai', help='macOS 钥匙串账号别名')
        command.add_argument('--state', type=Path, required=True, help='同一稿件复用的私有回执目录')
    submit.add_argument('--confirmed-title', required=True, help='本次授权保存的确切标题')
    return parser.parse_args()


def main():
    os.umask(0o077)
    args = args_for()
    try:
        if args.command == 'schedule-plan':
            notify = args.notify == 'on' if args.notify is not None else None
            plan = make_plan(args.title, args.kind, args.beijing_time, notify, args.confirmed)
            write_json(args.out, plan)
            print(json.dumps(plan, ensure_ascii=False))
            return
        if args.command == 'schedule-review':
            plan = json.loads(args.plan.read_text(encoding='utf-8'))
            observed = json.loads(args.observed.read_text(encoding='utf-8'))
            result = record_review(plan, observed, args.phase, args.state)
            print(json.dumps(result, ensure_ascii=False))
            return
        if args.command == 'verify-existing':
            receipt = json.loads(args.receipt.read_text(encoding='utf-8'))
            baseline = json.loads(args.baseline.read_text(encoding='utf-8'))
            result, readback = verify_existing(WeChat(args.account), receipt, baseline)
            if args.out:
                with args.out.open('x', encoding='utf-8') as output:
                    json.dump(readback, output, ensure_ascii=False, indent=2)
            print(json.dumps(result, ensure_ascii=False))
            return
        plan = Plan(args.manifest.resolve())
        if args.command == 'preview':
            with args.out.open('x', encoding='utf-8') as output:
                output.write(plan.preview())
            print(f'离线预览：{args.out}')
            return
        if args.command == 'save':
            require(args.confirmed_title == plan.title, '确切标题与稿件清单不符')
        api = WeChat(args.account)
        operation = save if args.command == 'save' else verify
        result = operation(api, plan, args.state.resolve())
        print(json.dumps(result, ensure_ascii=False))
    except (ValueError, WeChatError, KeyError, OSError, subprocess.SubprocessError) as exc:
        raise SystemExit(f'停止：{exc}') from None


if __name__ == '__main__':
    main()
