#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""分页式 Quiz 作答（老课：Previous/Next 翻页，最后一题 Next 后才出现 Submit）。
用法: quiz_answer_paged.py <url> @answers.json
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gca


def main():
    port = int(os.environ.get('GCA_PORT', str(gca.DEFAULT_PORT)))
    if len(sys.argv) < 3:
        print(json.dumps({'error': '用法: quiz_answer_paged.py <url> @answers.json'}, ensure_ascii=False))
        sys.exit(2)
    url = sys.argv[1]
    ans = sys.argv[2]
    real_path = os.path.expanduser(ans[1:] if ans.startswith('@') else ans)
    with open(real_path, encoding='utf-8') as f:
        answers = json.load(f)

    c = gca.client(port)
    gca.goto(c, url, wait=2.5)
    prep = gca.ev(c, gca.RETAKE_JS, 'NONE')
    if prep == 'NONE':
        prep = gca.ev(c, gca.START_JS, 'NONE')
    if prep in ('RETAKE', 'START'):
        time.sleep(2.0)

    # 等题目渲染
    for _ in range(12):
        seq = gca.evj(c, gca.LIN_JS, []) or []
        if sum(1 for x in seq if x.get('k') == 'S') >= len(answers):
            break
        time.sleep(0.8)

    # 一次性点选所有题（可能跨页，LIN_JS 读全部 DOM）
    expr = gca.CLICK_JS_TMPL.replace('ITEMS', json.dumps(answers, ensure_ascii=False))
    click = {}
    for _ in range(3):
        click = gca.evj(c, expr, {})
        time.sleep(0.6)

    # 循环点 Next，直到 submit-button 出现
    next_log = []
    for _ in range(30):
        if gca.ev(c, gca.HAS_SUBMIT_JS, 'NO') == 'YES':
            break
        n = gca.ev(c, gca.NEXT_JS, 'NONE')
        next_log.append(n)
        if n in ('NONE', 'DISABLED'):
            break
        time.sleep(1.0)

    # submit 出现后再点选一次（最后一题可能刚渲染）
    for _ in range(2):
        click = gca.evj(c, expr, {})
        time.sleep(0.5)
    time.sleep(0.8)
    sub = gca.ev(c, gca.SUBMIT_JS, 'NO')
    result = gca.poll_quiz_result(c, timeout=10.0, interval=1.0)
    print(json.dumps({'prep': prep, 'click': click, 'next': next_log, 'submit': sub, 'result': result}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
