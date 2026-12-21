#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把实验临时账号授权给「隔离配置」的本机 gcloud CLI（不动用户默认 gcloud 配置）。

用法：
  python3 lab_gcloud_auth.py --port 9999 --project qwiklabs-gcp-xxxx \
      [--email student-01-xxxx@qwiklabs.net] [--config-dir /tmp/gcloud_student]

流程（2026-12-21 实测，GSP1040 全任务用此方式跑通）：
  1. CLOUDSDK_CONFIG=<config-dir> gcloud auth login --no-launch-browser --brief
     —— stdin 必须保持打开（用命名管道 O_RDWR 持住），否则 gcloud 读到 EOF 直接退出。
  2. 从输出里抓 OAuth URL，在「已登录该临时账号」的 Chrome 标签页里打开。
  3. 账号选择器点该账号 → 同意授权 → 落到 sdk.cloud.google.com/authcode.html，页面显示授权码。
  4. 把授权码写回管道 → gcloud 完成登录；随后 gcloud config set project <project>。
"""
import argparse, json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gca

PICK_JS = r"""
(function(email){
  var els = [].slice.call(document.querySelectorAll('li,div[role=option],div[data-identifier],a,div'));
  var hit = els.filter(function(e){ return (e.innerText || '').indexOf(email) >= 0 && (e.innerText || '').length < 120; });
  if(!hit.length) return 'NOEL';
  hit[hit.length - 1].click();
  return 'CLICK ' + hit.length;
})
"""

CONSENT_JS = r"""
(function(){
  var bs = [].slice.call(document.querySelectorAll('button,div[role=button],a'));
  var b = bs.find(function(x){ return /^(继续|允许|Allow|Continue|我了解|I understand|确认|是，我接受)$/.test((x.innerText || x.textContent || '').trim()); });
  if(!b) return 'NOBTN';
  var t = (b.innerText || b.textContent || '').trim().slice(0, 16);
  b.click();
  return 'CLICK ' + t;
})
"""


def pick_page(port, prefer_email=''):
    ts = gca.CDPClient(port=port).targets()
    pages = [t for t in ts if t.get('type') == 'page']
    for t in pages:
        if 'accounts.google.com' in (t.get('url') or '') or 'console.cloud.google.com' in (t.get('url') or ''):
            return t['id']
    if pages:
        return pages[0]['id']
    return None


def run_gcloud(gcloud, cfg, args, timeout=30):
    env = dict(os.environ, CLOUDSDK_CONFIG=cfg)
    return subprocess.run([gcloud] + args, capture_output=True, text=True, timeout=timeout, env=env)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=9999)
    ap.add_argument('--project', required=True)
    ap.add_argument('--email', default='', help='临时账号邮箱（用于账号选择器定位）')
    ap.add_argument('--config-dir', default='/tmp/gcloud_student')
    ap.add_argument('--gcloud', default='gcloud')
    ap.add_argument('--timeout', type=int, default=120)
    args = ap.parse_args()
    if not args.project.startswith('qwiklabs-gcp-'):
        print(json.dumps({'ok': False, 'error': '只接受实验项目（qwiklabs-gcp-*）'}, ensure_ascii=False))
        sys.exit(2)
    if args.email and not args.email.endswith('@qwiklabs.net'):
        print(json.dumps({'ok': False, 'error': '只接受实验临时账号（@qwiklabs.net）'}, ensure_ascii=False))
        sys.exit(2)

    cfg = os.path.abspath(args.config_dir)
    os.makedirs(cfg, exist_ok=True)
    fifo = os.path.join(cfg, 'auth_in.fifo')
    logp = os.path.join(cfg, 'login.log')
    try:
        os.remove(fifo)
    except OSError:
        pass
    os.mkfifo(fifo)
    rw = os.open(fifo, os.O_RDWR)          # 关键：读写方式打开，不阻塞且不让子进程读到 EOF
    logf = open(logp, 'w')
    env = dict(os.environ, CLOUDSDK_CONFIG=cfg)
    proc = subprocess.Popen([args.gcloud, 'auth', 'login', '--no-launch-browser', '--brief'],
                            stdin=rw, stdout=logf, stderr=subprocess.STDOUT, env=env)
    oauth = None
    for _ in range(30):
        time.sleep(1.0)
        txt = open(logp).read() if os.path.exists(logp) else ''
        m = re.search(r'https://accounts\.google\.com/o/oauth2/auth\S+', txt)
        if m:
            oauth = m.group(0)
            break
    if not oauth:
        print(json.dumps({'ok': False, 'error': 'no_oauth_url', 'log': open(logp).read()[-400:]}, ensure_ascii=False))
        sys.exit(1)

    tid = pick_page(args.port)
    if not tid:
        print(json.dumps({'ok': False, 'error': 'no_chrome_page'}, ensure_ascii=False))
        sys.exit(1)
    c = gca.CDPClient(port=args.port)
    c.connect_page(tid)
    try:
        c.navigate(oauth, timeout=45)
    except Exception:
        pass
    time.sleep(5.0)

    code = None
    deadline = time.time() + args.timeout
    stages = []
    while time.time() < deadline:
        u = (gca.ev(c, 'location.href', '') or '')
        t = (gca.ev(c, 'document.body ? document.body.innerText.slice(0, 4000) : ""', '') or '')
        stages.append(u[:80])
        if 'sdk.cloud.google.com' in u or 'authcode' in u:
            m = re.search(r'(4/[0-9A-Za-z_\-]{25,})', t) or re.search(r'\b[0-9A-Za-z_\-/]{24,}\b', t)
            if m:
                code = m.group(1) if m.lastindex else m.group(0)
                break
        elif args.email and args.email in t:
            gca.ev(c, PICK_JS + '(%s)' % json.dumps(args.email), '')
        else:
            gca.ev(c, CONSENT_JS, '')
        time.sleep(2.5)

    if not code:
        print(json.dumps({'ok': False, 'error': 'no_auth_code', 'url': (gca.ev(c, 'location.href', '') or '')[:120],
                          'body': (gca.ev(c, 'document.body ? document.body.innerText.slice(0, 300) : ""', '') or '')},
                         ensure_ascii=False))
        sys.exit(1)

    os.write(rw, (code + '\n').encode())
    time.sleep(7.0)
    who = run_gcloud(args.gcloud, cfg, ['auth', 'list', '--format=value(account)'])
    accounts = [x.strip() for x in (who.stdout or '').splitlines() if x.strip()]
    account = args.email if args.email in accounts else (accounts[0] if accounts else '')
    ok = bool(account) and (not args.email or account == args.email) and account.endswith('@qwiklabs.net')
    if ok:
        run_gcloud(args.gcloud, cfg, ['config', 'set', 'project', args.project])
    try:
        os.remove(logp)                 # 登录日志含 OAuth URL，成功后删除
    except OSError:
        pass
    print(json.dumps({'ok': ok, 'account': account, 'project': args.project,
                      'config_dir': cfg, 'hosts_seen': len(stages)},
                     ensure_ascii=False, indent=1))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
