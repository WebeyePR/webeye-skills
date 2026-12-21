#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用实验临时账号（student-xx@qwiklabs.net）登录 Google 的自动化助手。

用法：
  LAB_PASSWORD='xxxx' python3 lab_login.py --port 9999 --email student-01-xxxx@qwiklabs.net --project qwiklabs-gcp-...
  （--password 仅调试兜底；密码优先走环境变量，避免留在命令行/历史里）

实测结论（2026-12-21）：
  - 必须用「干净 profile」的独立 Chrome 实例（没有既有 Google 会话），否则会先出账号选择器。
  - 新实验临时账号：密码页之后只出「欢迎使用新账号 → 我了解」条款页，点掉即登录成功；
    随后地址栏可能显示 accounts.google.com/v3/signin/unknownerror，但会话已建立——用控制台 URL 复核。
  - 若密码页之后进入 challenge/iap（「验证身份 / Verify it's you」要求手机验证）：
    该临时账号已被 Google 风控拦下，此实例无法继续；换实验重新生成账号比换出口 IP 更有效。
"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gca

NEXT_JS = r"""
(function(){
  var bs = [].slice.call(document.querySelectorAll('button,div[role=button],a'));
  var b = bs.find(function(x){ return /^(下一步|Next)$/.test((x.innerText || x.textContent || '').trim()); });
  if(!b) return 'NOBTN';
  b.click();
  return 'CLICK';
})()
"""

ACCEPT_JS = r"""
(function(){
  var bs = [].slice.call(document.querySelectorAll('button,div[role=button],a'));
  var b = bs.find(function(x){ return /^(我了解|I understand|我接受|Accept|继续|Continue|确认)$/.test((x.innerText || x.textContent || '').trim()); });
  if(!b) return 'NOBTN';
  var t = (b.innerText || b.textContent || '').trim().slice(0, 16);
  b.click();
  return 'CLICK ' + t;
})()
"""


def body(c):
    return (gca.ev(c, 'document.body ? document.body.innerText.slice(0, 3000) : ""', '') or '')


def url(c):
    return (gca.ev(c, 'location.href', '') or '')


def type_into(c, sel, text):
    ok = gca.ev(c, """(function(){var e=document.querySelector(%s); if(!e) return 'NOEL'; e.focus(); e.click(); return 'OK';})()"""
                % json.dumps(sel))
    if ok != 'OK':
        return ok
    time.sleep(0.3)
    c.send('Input.insertText', {'text': text})
    time.sleep(0.4)
    return 'TYPED'


def click_next(c):
    return gca.ev(c, NEXT_JS, 'NOBTN')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=int(os.environ.get('GCA_PORT', '9999')))
    ap.add_argument('--email', required=True)
    ap.add_argument('--password', default=None, help='临时密码；不传则读环境变量 LAB_PASSWORD（避免出现在命令行/历史里）')
    ap.add_argument('--project', default='', help='用于登录后复核控制台可进入')
    ap.add_argument('--timeout', type=int, default=90)
    args = ap.parse_args()
    if not args.password:
        args.password = os.environ.get('LAB_PASSWORD', '')
    if not args.password:
        print(json.dumps({'ok': False, 'error': '缺少密码：用 LAB_PASSWORD 环境变量或 --password 传入'}, ensure_ascii=False))
        sys.exit(2)
    if not args.email.endswith('@qwiklabs.net'):
        print(json.dumps({'ok': False, 'error': '只接受实验临时账号（@qwiklabs.net）'}, ensure_ascii=False))
        sys.exit(2)
    if args.project and not args.project.startswith('qwiklabs-gcp-'):
        print(json.dumps({'ok': False, 'error': '只接受实验项目（qwiklabs-gcp-*）'}, ensure_ascii=False))
        sys.exit(2)

    c = gca.client(args.port)
    try:
        c.navigate('https://accounts.google.com/signin', timeout=40)
    except Exception:
        pass
    time.sleep(4.0)
    stages = ['start ' + url(c)[:80]]
    if 'identifier' in url(c):
        r = type_into(c, 'input#identifierId', args.email)
        stages.append('email ' + r)
        stages.append('next1 ' + click_next(c))
        for _ in range(10):
            time.sleep(2.0)
            if 'challenge/pwd' in url(c):
                break
    if 'challenge/pwd' in url(c):
        r = type_into(c, 'input[type=password]', args.password)
        stages.append('pwd ' + r)
        stages.append('next2 ' + click_next(c))
    status, detail = 'unknown', ''
    deadline = time.time() + args.timeout
    while time.time() < deadline:
        time.sleep(2.5)
        u, t = url(c), body(c)
        stages.append('at ' + u[:90])
        if 'challenge/iap' in u or 'Verify it' in t or '验证身份' in t or '确认是您本人' in t:
            status, detail = 'blocked_verification', '出现手机验证=当前登录环境有问题（浏览器/IP/会话被判定可疑），不是 Lab 或密码错误。STOP：停下向用户报告现象并给建议（改做别的 Lab / 由用户确认是否重开实验 / 用户自行换环境或完成验证），等确认再行动；不要反复换节点重试'
            break
        if 'speedbump' in u or '我了解' in t or 'I understand' in t:
            r = gca.ev(c, ACCEPT_JS, 'NOBTN')
            stages.append('accept ' + str(r))
            continue
        if 'accounts.google.com' not in u:
            status = 'left_accounts'
            break
    if status == 'unknown' and 'accounts.google.com' not in url(c):
        status = 'left_accounts'

    console_ok = None
    if args.project and status != 'blocked_verification':
        try:
            c.navigate('https://console.cloud.google.com/home/dashboard?project=' + args.project, timeout=45)
        except Exception:
            pass
        time.sleep(6.0)
        u, t = url(c), body(c)
        console_ok = ('console.cloud.google.com' in u) and (('Cloud' in t) or ('Google Cloud' in t))
        if console_ok:
            status = 'ok'
        elif status == 'left_accounts':
            status = 'console_unverified'
        stages.append('console ' + u[:90])

    ok = status == 'ok'
    print(json.dumps({'ok': ok, 'status': status, 'detail': detail, 'console_ok': console_ok,
                      'url': url(c)[:120], 'stages': stages[-8:]}, ensure_ascii=False, indent=1))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
