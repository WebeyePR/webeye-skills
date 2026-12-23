#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""单连接完成 quiz: 导航->retake->点选->提交->轮询读结果。全程不重复 goto。"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gca


def main():
    if len(sys.argv) < 3:
        print(json.dumps({'error': '用法: quiz_answer_stable.py <url> <answers.json>'}, ensure_ascii=False))
        sys.exit(2)
    url = sys.argv[1]
    ansfile = os.path.expanduser(sys.argv[2][1:] if sys.argv[2].startswith('@') else sys.argv[2])
    with open(ansfile, encoding='utf-8') as f:
        answers = json.load(f)
    port = int(os.environ.get('GCA_PORT', str(gca.DEFAULT_PORT)))
    c = gca.client(port)

    gca.goto(c, url, wait=3.0)
    prep = gca.ev(c, gca.RETAKE_JS, 'NONE')
    if prep == 'NONE':
        prep = gca.ev(c, gca.START_JS, 'NONE')
    if prep in ('RETAKE', 'START'):
        time.sleep(3.0)

    # 等待题目渲染
    for _ in range(15):
        seq = gca.evj(c, gca.LIN_JS, []) or []
        if sum(1 for x in seq if x.get('k') == 'S') >= len(answers):
            break
        time.sleep(0.8)

    # 诊断：目标选项当前 on 状态
    DIAG = r"""(function(){const items=ITEMS;function clean(s){return (s||'').replace(/\s+/g,' ').trim()}
function isOn(node){const inner=node.shadowRoot&&node.shadowRoot.querySelector('input[type=checkbox],input[type=radio]');if(inner&&typeof inner.checked==='boolean')return inner.checked===true;return node.checked===true||node.getAttribute('aria-checked')==='true'||node.hasAttribute('checked');}
let seq=[];function lin(n,d){if(d>25||!n)return;const tag=n.tagName||'';if(tag==='QL-ITEM-STEM')seq.push({k:'S',t:clean(n.innerText||n.textContent)});else if(tag==='MD-RADIO'||tag==='MD-CHECKBOX')seq.push({k:'O',el:n,t:tag,l:clean(n.getAttribute('aria-label')||n.getAttribute('data-aria-label'))});if(n.shadowRoot)lin(n.shadowRoot,d+1);for(const ch of (n.children||[]))lin(ch,d+1)}lin(document,0);
let groups=[],cur=null;for(const x of seq){if(x.k==='S'){cur={stem:clean(x.t).toLowerCase(),opts:[]};groups.push(cur)}else if(x.k==='O'&&cur)cur.opts.push(x)}
let out=[];items.forEach((it,i)=>{let g=groups.find(gg=>it.kw&&gg.stem.includes(clean(it.kw).toLowerCase()))||groups[i];if(!g){out.push('Q'+i+':NOGROUP');return}it.opts.forEach(w=>{const wc=clean(w);let o=g.opts.find(oo=>oo.l===wc||(it.fuzzy&&oo.l.indexOf(wc)>=0));if(!o){out.push('Q'+i+':NOMATCH:'+wc.slice(0,20));return}out.push('Q'+i+':'+wc.slice(0,18)+':on='+isOn(o.el))})});
return JSON.stringify(out)})()"""
    diag = gca.evj(c, DIAG.replace('ITEMS', json.dumps(answers, ensure_ascii=False)), [])
    print('DIAG:', json.dumps(diag, ensure_ascii=False), flush=True)

    # 点选（三轮）
    expr = gca.CLICK_JS_TMPL.replace('ITEMS', json.dumps(answers, ensure_ascii=False))
    res = {}
    for _ in range(3):
        res = gca.evj(c, expr, {}) or {}
        time.sleep(0.7)
    time.sleep(1.0)
    sub = gca.ev(c, gca.SUBMIT_JS, 'NO')
    result = gca.poll_quiz_result(c, timeout=10.0, interval=1.0)
    print(json.dumps({'prep': prep, 'click': res, 'submit': sub, 'result': result}, ensure_ascii=False, indent=1), flush=True)


if __name__ == '__main__':
    main()
