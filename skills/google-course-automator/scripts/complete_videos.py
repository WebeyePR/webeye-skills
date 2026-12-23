#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量完成指定 course_template 的视频活动（点 complete_button）。
用法:
  complete_videos.py <template_id>
  complete_videos.py "https://partner.skills.google/course_templates/327?locale=zh"
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gca

COMPLETE_JS = r'''(function(){
  var h=null;
  const s=new Set();
  function w(x,d){
    if(!x||s.has(x)||d>20||h)return;
    s.add(x);
    for(const e of (x.querySelectorAll?x.querySelectorAll('*'):[])){
      if(e.shadowRoot)w(e.shadowRoot,d+1);
      if(h)return;
      const tag=(e.tagName||'').toLowerCase();
      if(tag==='ql-button'&&/complete_button/i.test(e.getAttribute('href')||'')){h=e;return;}
    }
  }
  w(document,0);
  if(!h)return 'NONE';
  if(h.hasAttribute('disabled'))return 'DISABLED';
  h.scrollIntoView({block:'center'});
  h.click();
  return 'CLICKED';
})()'''


def main():
    port = int(os.environ.get('GCA_PORT', str(gca.DEFAULT_PORT)))
    target = sys.argv[1] if len(sys.argv) > 1 else ''
    if not target:
        print(json.dumps({'error': '用法: complete_videos.py <template_id | course_url>'}, ensure_ascii=False))
        sys.exit(2)

    if target.startswith('http://') or target.startswith('https://'):
        url = target
        origin = gca.resolve_origin(url)
    else:
        origin = gca.BASE
        url = origin + '/course_templates/{}?locale=zh'.format(target)

    c = gca.client(port)
    gca.goto(c, url, wait=2.5)
    acts = gca.evj(c, gca.READ_ACTS_JS, [])
    if not isinstance(acts, list):
        print(json.dumps({'error': '未找到 ql-contents-menu', 'url': url}, ensure_ascii=False))
        sys.exit(1)

    videos = [a['href'] for a in acts if '/video/' in (a.get('href') or '') and not a.get('complete')]
    print('待完成视频', len(videos), flush=True)

    ok = 0
    for i, h in enumerate(videos, 1):
        full_url = gca.absurl(h, origin)
        gca.goto(c, full_url, wait=1.8)
        old_url = gca.ev(c, 'location.href', '')
        st = gca.ev(c, COMPLETE_JS, 'ERR')
        if st == 'CLICKED':
            ok += 1
            # 短轮询确认页面跳转或完成生效，避免未完成 POST 就切走
            for _ in range(8):
                time.sleep(0.4)
                if gca.ev(c, 'location.href', '') != old_url:
                    break
        print('[{}/{}] {} {}'.format(i, len(videos), h.split('/')[-1].split('?')[0], st), flush=True)
        time.sleep(0.4)
    print('完成', ok, '/', len(videos))


if __name__ == '__main__':
    main()
