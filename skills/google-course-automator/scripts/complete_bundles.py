#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量完成 html_bundle 活动（实测机制，2026-12-21）。

机制：html_bundle 纯 goto / 点 Next 都不会标记完成；必须进入课程页里 `ql-iframe`
指向的 storage.googleapis.com/cloud-training iframe，把其中最大的滚动容器一路滚到底，
平台才会把该活动记为完成。

用法：
  python3 complete_bundles.py "<课程URL>" [<课程URL> ...] [--port 9333]
示例：
  python3 complete_bundles.py "https://partner.skills.google/paths/85/course_templates/53?locale=zh"
"""
import argparse, json, os, sys, time
from urllib.parse import urlparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gca

SCROLL_INFO = r"""
(function(){
  var best = null;
  document.querySelectorAll('*').forEach(function(e){
    if(e.scrollHeight > e.clientHeight + 50 && e.clientHeight > 80){
      if(!best || e.scrollHeight > best.scrollHeight) best = e;
    }
  });
  if(!best) return 'NONE';
  if(best.scrollTop + best.clientHeight < best.scrollHeight - 3){
    best.scrollTop = best.scrollTop + Math.max(250, Math.floor(best.clientHeight * 0.75));
  }
  return best.scrollTop + '|' + best.clientHeight + '|' + best.scrollHeight;
})()
"""


def connect_iframe(port, tries=5):
    for _ in range(tries):
        try:
            ts = [t for t in gca.CDPClient(port=port).targets()
                  if t.get('type') == 'iframe'
                  and 'storage.googleapis.com' in (t.get('url') or '')
                  and 'cloud-training' in (t.get('url') or '')]
        except Exception:
            ts = []
        if ts:
            try:
                c2 = gca.CDPClient(port=port)
                c2.connect_page(ts[0]['id'])
                return c2
            except Exception as e:
                print('   connect retry:', str(e)[:60], flush=True)
                time.sleep(1.2)
        else:
            time.sleep(1.0)
    return None


def scroll_to_bottom(c2, maxsteps=500):
    stuck, last = 0, None
    for i in range(maxsteps):
        r = gca.ev(c2, SCROLL_INFO, 'NONE')
        if not isinstance(r, str) or r == 'NONE':
            time.sleep(0.4)
            continue
        last = r
        try:
            st, ch, sh = [float(x) for x in r.split('|')]
        except Exception:
            time.sleep(0.4)
            continue
        if st + ch >= sh - 3:
            time.sleep(0.8)
            r2 = gca.ev(c2, SCROLL_INFO, 'NONE')
            try:
                st2, ch2, sh2 = [float(x) for x in (r2 or 'NONE').split('|')]
            except Exception:
                st2, ch2, sh2 = st, ch, sh
            if st2 + ch2 >= sh2 - 3:
                stuck += 1
                if stuck >= 2:
                    return 'BOTTOM steps=%d sh=%d' % (i + 1, int(sh2))
            else:
                stuck = 0
        time.sleep(0.32)
    return 'MAXSTEPS last=%s' % last


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('urls', nargs='+', help='课程/路径页 URL（如 .../course_templates/53?locale=zh）')
    ap.add_argument('--port', type=int, default=gca.DEFAULT_PORT)
    args = ap.parse_args()

    c = gca.client(args.port)
    for url in args.urls:
        origin = '{u.scheme}://{u.netloc}'.format(u=urlparse(url))
        gca.goto(c, url, wait=2.5)
        acts = gca.evj(c, gca.READ_ACTS_JS, []) or []
        bundles = [(a.get('href'), a.get('title', '')) for a in acts
                   if '/html_bundles/' in (a.get('href') or '') and not a.get('complete')]
        print('== %s: %d incomplete html_bundles' % (url.split('/')[-1].split('?')[0], len(bundles)), flush=True)
        for h, title in bundles:
            c2, st = None, None
            for attempt in (1, 2):                      # 首次 NO_IFRAME 多为加载时序，重访一次
                gca.goto(c, origin + h, wait=2.5 if attempt == 1 else 3.0)
                c2 = connect_iframe(args.port)
                if c2:
                    try:
                        st = scroll_to_bottom(c2)
                    except Exception as e:
                        st = 'ERR ' + str(e)[:100]
                    finally:
                        try:
                            c2.close()
                        except Exception:
                            pass
                    break
            if not c2:
                print('  NO_IFRAME %s | %s（重访一次仍无 iframe，跳过；稍后 read-acts 复查 complete）'
                      % (h.split('/')[-1].split('?')[0], title[:24]), flush=True)
                continue
            print('  %s %s | %s' % (h.split('/')[-1].split('?')[0], st, title[:24]), flush=True)
            time.sleep(0.8)
    print('done', flush=True)


if __name__ == '__main__':
    main()
