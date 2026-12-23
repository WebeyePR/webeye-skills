#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""提交课程满意度调查（course_surveys）。用法: submit_survey.py <survey_url>
每题选正面项：满意度类 value=5，平衡/中立类 value=3，N/A 类 value=0 不选。
已支持 Shadow DOM 递归与中英文 Submit/提交 按钮。"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gca

# 递归（含 Shadow DOM）按 name 分组，选每组最高 value（N/A=0 不选）
PICK_JS = r'''(function(){
  var groups={};
  function walk(root, d){
    if(!root||d>20)return;
    root.querySelectorAll('input[type=radio]').forEach(function(r){
      var n=r.name||''; if(!n) return;
      var m=n.match(/\[(\d+)\]\[response\]/); var k=m?m[1]:n;
      var v=parseInt(r.value,10);
      if(isNaN(v)) v=0;
      if(!groups[k]||v>groups[k].v) groups[k]={el:r,v:v};
    });
    root.querySelectorAll('*').forEach(function(e){if(e.shadowRoot)walk(e.shadowRoot,d+1);});
  }
  walk(document,0);
  var picked=[];
  Object.keys(groups).forEach(function(k){
    var g=groups[k];
    if(g.v===0) return;
    g.el.scrollIntoView({block:'center'});
    g.el.click();
    picked.push(k+':'+g.v);
  });
  return JSON.stringify(picked);
})()'''

# 递归 Shadow DOM 找 Submit / 提交 按钮
SUBMIT_JS = r'''(function(){
  var found=null;
  function w(x,d){if(d>18||found)return;try{Array.from(x.querySelectorAll('*')).forEach(function(e){
    if(found)return; if(e.shadowRoot)w(e.shadowRoot,d+1);
    var t=(e.textContent||e.value||e.getAttribute('label')||'').trim();
    if((e.tagName==='QL-BUTTON'||e.tagName==='BUTTON'||e.tagName==='INPUT')&&/^(submit|提交)$/i.test(t)) found=e;
  });}catch(y){}}
  w(document,0); if(!found) return 'NO_BUTTON';
  if(found.hasAttribute('disabled')) return 'DISABLED';
  found.scrollIntoView({block:'center'});
  found.click(); return 'CLICKED';
})()'''


def main():
    port = int(os.environ.get('GCA_PORT', str(gca.DEFAULT_PORT)))
    url = sys.argv[1] if len(sys.argv) > 1 else None
    if not url:
        print(json.dumps({'error': '用法: submit_survey.py <survey_url>'}, ensure_ascii=False))
        sys.exit(2)

    c = gca.client(port)
    gca.goto(c, url, wait=3.0)
    picked = gca.evj(c, PICK_JS, []) or []
    time.sleep(0.8)
    st = gca.ev(c, SUBMIT_JS, 'NO_BUTTON')
    time.sleep(3.0)
    text = gca.ev(c, 'document.body?document.body.innerText.slice(0,6000):""', '') or ''
    done = ('Completed:' in text or '已完成' in text or 'submitted' in text.lower() or 'thank' in text.lower() or '感谢' in text)
    print(json.dumps({'url': url, 'picked': picked, 'submit': st, 'done': done,
                      'snippet': text[:400]}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
