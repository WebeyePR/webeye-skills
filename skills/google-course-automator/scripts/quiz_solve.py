#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""稳健 Quiz 作答（吸收 640560/640571/645356 与 686272 攻坚经验）。
用法（两步，读题→作答分离，因 retake 会换题/选项，读题后不可再 retake）：
  1) python3 quiz_solve.py <url> read                 # 显式 retake→等 radio 可点且全部未选中→打印当前题目原文(JSON)
  2) Agent 读题判断，写 answers.json（kw=题干子串, opts=当前选项完整原文, fuzzy 可选）
  3) python3 quiz_solve.py <url> solve @answers.json  # 复用当前答题态：点选→读回选中态逐一比对+纠偏→提交→轮询读结果
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gca

# 统一读取内部 <input> 的真实 checked 状态（避免 host 属性滞后导致 VERIFY 错位）
IS_ON_FN = r"""function isOn(node){
  var inp=node.shadowRoot&&node.shadowRoot.querySelector('input[type=radio],input[type=checkbox]');
  if(inp&&typeof inp.checked==='boolean')return inp.checked===true;
  return node.checked===true||node.getAttribute('aria-checked')==='true'||node.hasAttribute('checked');
}"""

READ_JS = r'''(function(){
  ''' + IS_ON_FN + r'''
  function lin(n,d,seq){if(d>25||!n)return;const tag=n.tagName||'';
    if(tag==='QL-ITEM-STEM')seq.push({k:'S',t:(n.innerText||n.textContent||'').trim()});
    else if(tag==='MD-RADIO'||tag==='MD-CHECKBOX')seq.push({k:'O',t:(n.getAttribute('aria-label')||n.getAttribute('data-aria-label')||''),dis:n.hasAttribute('disabled'),sel:isOn(n),type:tag});
    if(n.shadowRoot)lin(n.shadowRoot,d+1,seq);
    for(const c of (n.children||[]))lin(c,d+1,seq);}
  var seq=[];lin(document,0,seq);var out=[],cur=null;
  for(const x of seq){if(x.k==='S'){cur={stem:x.t,opts:[]};out.push(cur);}else if(x.k==='O'&&cur)cur.opts.push(x);}
  return JSON.stringify(out);})()'''

# 选项匹配：精确匹配优先，仅当 fuzzy=true 或目标文本足够长时允许包含匹配，避免短文本误命中
MATCH_OPT_FN = r"""function matchOpt(opts, want, fuzzy){
  var exact=opts.find(function(oo){return oo.l===want;});
  if(exact)return exact;
  if(fuzzy)return opts.find(function(oo){return oo.l.indexOf(want)>=0;})||null;
  if(want.length>=12)return opts.find(function(oo){return oo.l.indexOf(want)>=0||want.indexOf(oo.l)>=0;})||null;
  return null;
}"""

PICK_TMPL = r'''(function(){const items=ITEMS;
 ''' + IS_ON_FN + MATCH_OPT_FN + r'''
 function cl(s){return (s||'').replace(/\s+/g,' ').trim();}
 function lin(n,d,seq){if(d>25||!n)return;const tag=n.tagName||'';
   if(tag==='QL-ITEM-STEM')seq.push({k:'S',t:cl(n.innerText||n.textContent)});
   else if(tag==='MD-RADIO'||tag==='MD-CHECKBOX')seq.push({k:'O',el:n,t:tag,l:cl(n.getAttribute('aria-label')||n.getAttribute('data-aria-label'))});
   if(n.shadowRoot)lin(n.shadowRoot,d+1,seq);
   for(const ch of (n.children||[]))lin(ch,d+1,seq);}
 var seq=[];lin(document,0,seq);var groups=[],cur=null;
 for(const x of seq){if(x.k==='S'){cur={stem:cl(x.t).toLowerCase(),opts:[]};groups.push(cur);}else if(x.k==='O'&&cur)cur.opts.push(x);}
 var clicked=[],notfound=[];
 items.forEach((it,i)=>{
   var g=groups.find(gg=>it.kw&&gg.stem.indexOf(cl(it.kw).toLowerCase())>=0)||groups[i];
   if(!g){notfound.push('Q'+i+':无此题');return;}
   it.opts.forEach(want=>{
     var wc=cl(want);
     var o=matchOpt(g.opts,wc,!!it.fuzzy);
     if(!o){notfound.push('Q'+i+':'+wc.slice(0,25));return;}
     if(!isOn(o.el)){o.el.scrollIntoView({block:'center'});o.el.focus();
       // 只点内部 input，绝不点 host（避免 md-radio/md-checkbox 相邻项偏移）
       var inp=o.el.shadowRoot&&o.el.shadowRoot.querySelector('input[type=radio],input[type=checkbox]');
       if(inp)inp.click(); else notfound.push('Q'+i+':NO_INPUT:'+wc.slice(0,18));
       clicked.push('Q'+i+':'+wc.slice(0,22));}
   });
 });
 return JSON.stringify({clicked,notfound,groups:groups.length});})()'''

# 核心闭环：读回真实选中态，目标未选→补点，非目标误选→取消。
VERIFY_TMPL = r'''(function(){const items=ITEMS;
 ''' + IS_ON_FN + MATCH_OPT_FN + r'''
 function cl(s){return (s||'').replace(/\s+/g,' ').trim();}
 function lin(n,d,seq){if(d>25||!n)return;const tag=n.tagName||'';
   if(tag==='QL-ITEM-STEM')seq.push({k:'S',t:cl(n.innerText||n.textContent)});
   else if(tag==='MD-RADIO'||tag==='MD-CHECKBOX')seq.push({k:'O',el:n,l:cl(n.getAttribute('aria-label')||n.getAttribute('data-aria-label'))});
   if(n.shadowRoot)lin(n.shadowRoot,d+1,seq);
   for(const ch of (n.children||[]))lin(ch,d+1,seq);}
 var seq=[];lin(document,0,seq);var groups=[],cur=null;
 for(const x of seq){if(x.k==='S'){cur={stem:cl(x.t).toLowerCase(),opts:[]};groups.push(cur);}else if(x.k==='O'&&cur)cur.opts.push(x);}
 function clickOpt(o,on){if(isOn(o.el)===on)return false;
   o.el.scrollIntoView({block:'center'});o.el.focus();
   var inp=o.el.shadowRoot&&o.el.shadowRoot.querySelector('input[type=radio],input[type=checkbox]');
   if(inp)inp.click();return true;}
 var fixes=[],report=[];
 items.forEach((it,i)=>{
   var g=groups.find(gg=>it.kw&&gg.stem.indexOf(cl(it.kw).toLowerCase())>=0)||groups[i];
   if(!g){report.push('Q'+i+':无此题');return;}
   var wantTexts=it.opts.map(w=>cl(w));
   var matched=[];
   wantTexts.forEach(function(want){var o=matchOpt(g.opts,want,!!it.fuzzy);
     if(o){matched.push(o);if(clickOpt(o,true))fixes.push('Q'+i+':选+'+want.slice(0,16));}});
   g.opts.forEach(function(o){if(matched.indexOf(o)<0){
     if(isOn(o.el)&&clickOpt(o,false))fixes.push('Q'+i+':撤-'+o.l.slice(0,16));}});
   var curSel=g.opts.filter(function(o){return isOn(o.el);}).map(o=>o.l.slice(0,20));
   report.push('Q'+i+':'+JSON.stringify(curSel));
 });
 return JSON.stringify({fixes,report,fixedCount:fixes.length});})()'''


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(json.dumps({'error': '用法: quiz_solve.py <url> [read|solve] [@answers.json]'}, ensure_ascii=False))
        sys.exit(2)
    port = int(os.environ.get('GCA_PORT', str(gca.DEFAULT_PORT)))
    url = argv[0]
    mode = argv[1] if len(argv) > 1 else 'read'

    c = gca.client(port)
    if mode == 'read':
        gca.goto(c, url, 3)
        # 轮询等 retake/start 按钮渲染并点击（复用公共 RETAKE_JS / START_JS）
        prep = 'NONE'
        for _ in range(10):
            prep = gca.ev(c, gca.RETAKE_JS, 'NONE')
            if prep == 'NONE':
                prep = gca.ev(c, gca.START_JS, 'NONE')
            if prep in ('RETAKE', 'START'):
                break
            time.sleep(1)
        # 等选项渲染、全部可点且全部未选中（排除上次答卷残留）
        data, stale = None, False
        for attempt in range(15):
            cand = gca.evj(c, READ_JS, []) or []
            radios = [o for g in cand for o in g.get('opts', [])]
            any_sel = any(o.get('sel') for o in radios)
            if attempt >= 8 and any_sel:
                stale = True
            if radios and all(not o.get('dis') for o in radios) and not any_sel:
                data = cand
                break
            time.sleep(0.8)
        if data is None:
            data = gca.evj(c, READ_JS, []) or []
        print(json.dumps({'prep': prep, 'stale_warning': stale, 'questions': data, 'count': len(data)}, ensure_ascii=False, indent=1))
        return
    if mode == 'solve':
        ans_path = argv[2] if len(argv) > 2 else None
        if not ans_path:
            print(json.dumps({'error': 'solve 需 answers.json'}, ensure_ascii=False)); sys.exit(2)
        real_path = os.path.expanduser(ans_path[1:] if ans_path.startswith('@') else ans_path)
        with open(real_path, encoding='utf-8') as f:
            answers = json.load(f)
        pick_expr = PICK_TMPL.replace('ITEMS', json.dumps(answers, ensure_ascii=False))
        verify_expr = VERIFY_TMPL.replace('ITEMS', json.dumps(answers, ensure_ascii=False))
        log = gca.evj(c, pick_expr, {})
        time.sleep(0.7)
        verify, stable_rounds, rnd = {}, 0, 0
        # 连续 2 轮 fixedCount=0 才算稳定，降低异步回弹风险
        for rnd in range(6):
            verify = gca.evj(c, verify_expr, {})
            fixed_total = verify.get('fixedCount', -1)
            time.sleep(0.5)
            if fixed_total == 0 and not log.get('notfound'):
                stable_rounds += 1
                if stable_rounds >= 2:
                    break
            else:
                stable_rounds = 0
        sub = gca.ev(c, gca.SUBMIT_JS, 'NO')
        # 轮询等待结果页渲染（修复固定 sleep(3) 误判“假未过”）
        result = gca.poll_quiz_result(c, timeout=10.0, interval=1.0)
        print(json.dumps({'round': rnd + 1, 'pick': log, 'verify': verify, 'submit': sub, 'result': result}, ensure_ascii=False, indent=1))
        return
    print(json.dumps({'error': 'mode 只能是 read / solve'}, ensure_ascii=False)); sys.exit(2)


if __name__ == '__main__':
    main()
