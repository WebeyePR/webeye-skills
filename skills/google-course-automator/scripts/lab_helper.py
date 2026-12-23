#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lab 页操作助手（基于 2026-12-21 GSP1040 实测流程）。

子命令：
  info  <lab_url>            只读：实验标题/时长(chips)/控制与计时属性/当前得分/检查按钮数/凭据是否就绪
  creds <lab_url>            只读：解析面板里的临时账号（邮箱 / 密码 / 项目 ID）
  start <lab_url>            点「开始实验」并轮询凭据（默认最多 120 秒）
  check <lab_url>            依次点所有「检查我的进度」，读到 100/100 或点完为止
  end   <lab_url>            点「结束实验」→ 确认框，随后回读状态

约定：
  - 先在已登录 skills.google 的浏览器里打开 lab_url（或直接传 URL，本脚本会导航过去）。
  - 不伪造请求、不改后台；只点页面自带按钮。
  - 产生的临时账号/密码只在本次输出里，不写任何文件；实验结束即失效。
"""
import os, sys, json, time, re, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gca

READ_JS = r"""
(function(){
  function all(root, acc){ root.querySelectorAll('*').forEach(function(e){ acc.push(e); if(e.shadowRoot) all(e.shadowRoot, acc); }); return acc; }
  var els = all(document, []);
  var h = document.querySelector('ql-lab-header');
  function pj(s){ try { return JSON.parse(s || '{}'); } catch(e){ return {}; } }
  var out = {url: location.href, score: '', creds: [], check: 0, hdr: null};
  if(h){
    out.hdr = {title: h.getAttribute('labtitle') || '', chips: pj(h.getAttribute('chips')),
               control: pj(h.getAttribute('labcontrolbutton')), timer: pj(h.getAttribute('labtimer')),
               provisioning: h.getAttribute('provisioning') || ''};
  }
  var sc = document.querySelector('.js-lab-assessment-total-score');
  if(sc) out.score = (sc.innerText || '').trim();
  var seen = {};
  els.forEach(function(e){
    if(e.tagName === 'QL-COPYABLE-INPUT'){
      var v = (e.value !== undefined && e.value) || e.getAttribute('value') || '';
      if(v && !/^https?:/.test(v) && !seen[v]){ seen[v] = 1; out.creds.push(String(v)); }
    }
  });
  out.check = document.querySelectorAll('ql-button.js-show-run-step-button').length;
  return JSON.stringify(out);
})()
"""

START_JS = r"""
(function(){
  function all(root, acc){ root.querySelectorAll('*').forEach(function(e){ acc.push(e); if(e.shadowRoot) all(e.shadowRoot, acc); }); return acc; }
  var els = all(document, []);
  var b = els.find(function(e){
    return e.tagName === 'QL-BUTTON' && /title-card/.test(e.className || '') &&
           /开始|Start/i.test((e.textContent || '') + ' ' + (e.shadowRoot ? e.shadowRoot.textContent : ''));
  });
  if(!b) b = els.find(function(e){ return e.tagName === 'QL-BUTTON' && /title-card/.test(e.className || ''); });
  if(!b) return 'NOBTN';
  b.click();
  if(b.shadowRoot){ var x = b.shadowRoot.querySelector('button'); if(x) x.click(); }
  return 'CLICKED';
})()
"""

CONFIRM_JS = r"""
(function(){
  function all(root, acc){ root.querySelectorAll('*').forEach(function(e){ acc.push(e); if(e.shadowRoot) all(e.shadowRoot, acc); }); return acc; }
  var cands = all(document, []).filter(function(e){
    if(e.tagName !== 'QL-BUTTON' && e.tagName !== 'BUTTON') return false;
    var r = e.getBoundingClientRect();
    if(!(r.width > 0 && r.height > 0)) return false;
    var t = (e.textContent || '').trim();
    if(/取消|关闭|Cancel/i.test(t)) return false;
    return /^(确认|确定|是|继续|OK|Yes|Confirm)$/.test(t) || /开始此实验|确认结束/.test(t);
  });
  if(!cands.length) return 'NONE';
  cands[0].click();
  return 'CONFIRM:' + (cands[0].textContent || '').trim().slice(0, 20);
})()
"""

CHECK_JS = r"""
(function(i){
  var bs = document.querySelectorAll('ql-button.js-show-run-step-button');
  var b = bs[i];
  if(!b) return 'NOIDX';
  if(typeof b.scrollIntoView === 'function') b.scrollIntoView({block:'center'});
  b.click();
  return 'CLICKED';
})
"""

CHECK_MSG_JS = r"""
(function(){
  var t = (document.body ? document.body.innerText : '').replace(/\s+/g, ' ');
  var hits = t.match(/Assessment Completed!|Score:\s*\d+\s*\/\s*100|Not quite|Try again|Check my progress\s*\d+\s*\/\s*\d+|Great work|Almost there|得分[:：]\s*\d+\s*\/\s*100|评估已完成|未通过|请重试/gi) || [];
  return JSON.stringify(hits.slice(-6));
})()
"""

END_JS = r"""
(function(){
  function all(root, acc){ root.querySelectorAll('*').forEach(function(e){ acc.push(e); if(e.shadowRoot) all(e.shadowRoot, acc); }); return acc; }
  var els = all(document, []);
  var b = els.find(function(e){
    if(e.tagName !== 'QL-BUTTON' && e.tagName !== 'MD-TEXT-BUTTON') return false;
    var t = (e.textContent || '').trim();
    var st = e.shadowRoot ? (e.shadowRoot.textContent || '').trim() : '';
    return /^(结束实验|End Lab)$/i.test(t) || /^(结束实验|End Lab)$/i.test(st);
  });
  if(!b) return 'NOEND';
  b.click();
  return 'END_CLICKED';
})()
"""

RATE_BOX_JS = r"""
(function(){
  var e = document.querySelector('#lab-review-rateit .rateit-range');
  if(!e) return null;
  var r = e.getBoundingClientRect();
  return r.width > 0 ? {x: r.x, y: r.y, w: r.width, h: r.height} : null;
})()
"""

RATE_SUBMIT_JS = r"""
(function(){
  var b = document.querySelector('ql-button#submit');
  if(!b) return 'NOSUBMIT';
  if(b.hasAttribute('disabled')) return 'DISABLED';
  var r = b.getBoundingClientRect();
  if(r.width > 0) return JSON.stringify({x: r.x + r.width/2, y: r.y + r.height/2});
  b.click();
  return 'DOM_CLICKED';
})()
"""

SURE_JS = r"""
(function(){
  function all(root, acc){ root.querySelectorAll('*').forEach(function(e){ acc.push(e); if(e.shadowRoot) all(e.shadowRoot, acc); }); return acc; }
  function inDialog(e){
    var n = e;
    for(var i = 0; i < 12 && n; i++){
      var tag = (n.tagName || '');
      var role = (n.getAttribute && n.getAttribute('role')) || '';
      var cls = (n.className || '').toString();
      if(tag === 'QL-DIALOG' || role === 'dialog' || /modal|dialog/i.test(cls)) return true;
      n = n.parentNode || (n.getRootNode && n.getRootNode().host) || null;
    }
    return false;
  }
  var els = all(document, []);
  var sure = els.filter(function(e){ return e.id === 'js-are-you-sure-button'; });
  if(sure.length){ sure[0].click(); return 'SURE_CLICKED'; }
  var b = els.find(function(e){
    if(e.tagName !== 'QL-BUTTON' && e.tagName !== 'BUTTON') return false;
    var r = e.getBoundingClientRect();
    if(!(r.width > 0 && r.height > 0)) return false;
    var t = (e.textContent || '').trim();
    return /^(确认|确定|是|OK|Yes|End Lab|结束实验)$/i.test(t) && inDialog(e);
  });
  if(!b) return 'NOSURE';
  b.click();
  return 'SURE_FALLBACK:' + (b.textContent || '').trim().slice(0, 16);
})()
"""


def read_state(c):
    raw = gca.ev(c, READ_JS, '{}')
    try:
        return json.loads(raw) if isinstance(raw, str) else (raw or {})
    except Exception:
        return {}


_REGION_RE = re.compile(
    r'^(?:us|europe|asia|australia|northamerica|southamerica|me|africa)-[a-z]+\d+(?:-[a-z])?$'
)


def parse_creds(vals):
    """解析 Lab 凭据面板值：邮箱 / 密码 / 项目 ID，排除常见 GCP 区域名与纯数字干扰。"""
    out = {'email': None, 'password': None, 'project': None}
    for v in vals or []:
        v = str(v).strip()
        if not v:
            continue
        if out['email'] is None and '@' in v and '.' in v.split('@')[-1]:
            out['email'] = v
        elif out['project'] is None and v.startswith('qwiklabs-gcp-'):
            out['project'] = v
    for v in vals or []:
        v = str(v).strip()
        if not v or v in (out['email'], out['project']):
            continue
        if v.isdigit() or _REGION_RE.match(v.lower()):
            continue
        if 6 <= len(v) <= 32 and v.replace('_', '').replace('-', '').isalnum():
            out['password'] = v
            break
    return out


def open_lab(c, url, wait=2.5):
    if '/labs/' not in (url or ''):
        print(json.dumps({'ok': False, 'error': 'URL 不是 Lab 页（需含 /labs/）'}, ensure_ascii=False))
        sys.exit(2)
    gca.goto(c, url, wait=wait)


def cmd_info(args):
    c = gca.client(args.port)
    open_lab(c, args.url)
    st = read_state(c)
    st['parsed_creds'] = parse_creds(st.get('creds'))
    print(json.dumps(st, ensure_ascii=False, indent=1))


def cmd_creds(args):
    c = gca.client(args.port)
    open_lab(c, args.url, wait=1.5)
    st = read_state(c)
    print(json.dumps(parse_creds(st.get('creds')), ensure_ascii=False, indent=1))


def cmd_start(args):
    c = gca.client(args.port)
    open_lab(c, args.url, wait=3.0)
    st = read_state(c)
    creds = parse_creds(st.get('creds'))
    clicked = 'ALREADY_RUNNING' if creds.get('email') and creds.get('password') else gca.ev(c, START_JS, 'ERR')
    if clicked not in ('CLICKED', 'ALREADY_RUNNING'):
        print(json.dumps({'ok': False, 'clicked': clicked, 'error': '未找到开始按钮（ql-button.title-card）'},
                         ensure_ascii=False))
        sys.exit(1)
    deadline = time.time() + args.timeout
    confirmed = False
    while time.time() < deadline:
        time.sleep(2.0)
        st = read_state(c)
        creds = parse_creds(st.get('creds'))
        if creds.get('email') and creds.get('password') and creds.get('project'):
            break
        if clicked == 'CLICKED' and not confirmed:
            r = gca.ev(c, CONFIRM_JS, 'NONE')
            if r and r != 'NONE':
                confirmed = True
        # 兜底：若开始按钮仍在（首次点击未生效）且未出现确认框，不重复盲点，交给超时报错
    st = read_state(c)
    creds = parse_creds(st.get('creds'))
    ok = bool(creds.get('email') and creds.get('password') and creds.get('project'))
    pwd_out = '***' if (getattr(args, 'redact_password', False) and creds.get('password')) else creds.get('password')
    print(json.dumps({'ok': ok, 'clicked': clicked, 'confirmed': confirmed,
                      'title': (st.get('hdr') or {}).get('title'),
                      'timer': (st.get('hdr') or {}).get('timer'),
                      'email': creds.get('email'), 'password': pwd_out,
                      'project': creds.get('project')}, ensure_ascii=False, indent=1))
    if not ok:
        sys.exit(1)


def cmd_check(args):
    c = gca.client(args.port)
    open_lab(c, args.url, wait=2.5)
    st = read_state(c)
    n = int(st.get('check') or 0)
    print('score_before={} check_buttons={}'.format(st.get('score'), n), flush=True)
    if n == 0:
        print('NO_CHECK_BUTTONS：确认当前处于已开始的实验页（先 start）', file=sys.stderr)
        sys.exit(1)
    last_msgs = []
    for i in range(min(n, args.max)):
        r = gca.ev(c, CHECK_JS + '({})'.format(i), 'ERR')
        time.sleep(args.wait)
        st = read_state(c)
        score = st.get('score') or ''
        last_msgs = gca.evj(c, CHECK_MSG_JS, []) or []
        print('  [{}] {} -> {} {}'.format(i, r, score, ' | '.join(last_msgs[-2:])), flush=True)
        if score.strip() == '100/100':
            break
    print(json.dumps({'score': st.get('score'), 'check_buttons': n, 'messages': last_msgs}, ensure_ascii=False))


def _mouse_click_xy(c, x, y):
    """通过 CDP Input.dispatchMouseEvent 真实点击坐标（用于五星评分滑块/shadow submit）。"""
    c.send('Input.dispatchMouseEvent', {'type': 'mousePressed', 'x': x, 'y': y, 'button': 'left', 'clickCount': 1})
    time.sleep(0.05)
    c.send('Input.dispatchMouseEvent', {'type': 'mouseReleased', 'x': x, 'y': y, 'button': 'left', 'clickCount': 1})


def cmd_end(args):
    c = gca.client(args.port)
    open_lab(c, args.url, wait=2.5)
    r = gca.ev(c, END_JS, 'ERR')

    # 短轮询等待五星评分框或确认框渲染（避免慢网络下 2.5s 未渲染完就漏评）
    rated, rb, s = None, None, 'NONE'
    for _ in range(10):
        time.sleep(0.5)
        rb = gca.evj(c, RATE_BOX_JS, None)
        if isinstance(rb, dict) and rb.get('w', 0) > 0:
            break
        s = gca.ev(c, SURE_JS, 'NONE')
        if s and s != 'NOSURE':
            break

    # 兼容 partner.skills.google 的五星评分弹窗（存在则评 5 星并提交）
    if isinstance(rb, dict) and rb.get('w', 0) > 0:
        try:
            _mouse_click_xy(c, rb['x'] + rb['w'] - 6, rb['y'] + rb['h'] / 2)
            time.sleep(0.7)
            sub_res = gca.ev(c, RATE_SUBMIT_JS, 'NOSUBMIT')
            if isinstance(sub_res, str) and sub_res.startswith('{'):
                pt = json.loads(sub_res)
                _mouse_click_xy(c, pt['x'], pt['y'])
                rated = 'SUBMITTED_XY'
            else:
                rated = str(sub_res)
            time.sleep(2.5)
        except Exception as e:
            rated = 'RATE_ERR:' + str(e)[:60]
        s = gca.ev(c, SURE_JS, 'NONE')

    time.sleep(3.0)
    st = read_state(c)
    ctrl = (st.get('hdr') or {}).get('control') or {}
    running = bool(ctrl.get('running'))
    creds_left = len(st.get('creds') or [])
    done = (r == 'END_CLICKED') and (s != 'NOSURE') and (not running) and creds_left == 0
    print(json.dumps({'ok': done, 'end_click': r, 'rated': rated, 'confirm': s,
                      'running_after': running,
                      'timer_after': (st.get('hdr') or {}).get('timer'),
                      'creds_after': creds_left},
                     ensure_ascii=False, indent=1))
    if not done:
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description='Lab 页操作助手（info/creds/start/check/end）')
    sub = ap.add_subparsers(dest='cmd', required=True)
    for name, fn in (('info', cmd_info), ('creds', cmd_creds), ('start', cmd_start),
                     ('check', cmd_check), ('end', cmd_end)):
        sp = sub.add_parser(name)
        sp.add_argument('url')
        sp.add_argument('--port', type=int, default=gca.DEFAULT_PORT)
        if name == 'start':
            sp.add_argument('--timeout', type=int, default=120, help='等待凭据出现的秒数')
            sp.add_argument('--redact-password', action='store_true', help='不在标准输出中回显临时密码')
        if name == 'check':
            sp.add_argument('--wait', type=float, default=3.5, help='每次点击后的等待秒数')
            sp.add_argument('--max', type=int, default=20)
    args = ap.parse_args()
    {'info': cmd_info, 'creds': cmd_creds, 'start': cmd_start,
     'check': cmd_check, 'end': cmd_end}[args.cmd](args)


if __name__ == '__main__':
    main()
