#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""两段式 Quiz 作答，解决"读题 retake 一次、作答又 retake 导致选项集合变化"的坑。
用法：
  1) gca.py quiz-read <url> --retake              # 读题，浏览器停在答题态（选项已定）
  2) Agent 判断，写答案 JSON（kw=题干原文子串 + opts=当前选项原文，fuzzy 可选）
  3) quiz_answer_inplace.py <url> @answers.json   # 不 goto、不 retake，当前答题态直接点选+提交
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gca


def main():
    port = int(os.environ.get('GCA_PORT', str(gca.DEFAULT_PORT)))
    ans = sys.argv[2] if len(sys.argv) > 2 else None
    if not ans:
        print(json.dumps({'error': '用法: quiz_answer_inplace.py <url> @answers.json'}, ensure_ascii=False))
        sys.exit(2)

    path = os.path.expanduser(ans[1:] if ans.startswith('@') else ans)
    with open(path, encoding='utf-8') as f:
        answers = json.load(f)

    c = gca.client(port)
    # 关键：不 goto、不 retake。先确认当前页还在答题态
    cur = c.page_url()
    if 'quizzes/' not in cur:
        print(json.dumps({'error': '当前 tab 不在答题页，请先运行 gca.py quiz-read <url> --retake', 'current_url': cur}, ensure_ascii=False))
        sys.exit(3)

    expr = gca.CLICK_JS_TMPL.replace('ITEMS', json.dumps(answers, ensure_ascii=False))
    log = {}
    for _ in range(3):
        log = gca.evj(c, expr, {})
        time.sleep(0.6)

    # 分页式 quiz：当前页无 submit 时点 Next 推进，直到 submit 出现
    pages = []
    for _ in range(20):
        if gca.ev(c, gca.HAS_SUBMIT_JS, 'NO') == 'YES':
            break
        n = gca.ev(c, gca.NEXT_JS, 'NONE')
        pages.append(n)
        if n in ('NONE', 'DISABLED'):
            break
        time.sleep(1.0)
    st = gca.ev(c, gca.SUBMIT_JS, 'NO')
    result = gca.poll_quiz_result(c, timeout=10.0, interval=1.0)
    print(json.dumps({'click': log, 'pages': pages, 'submit': st, 'result': result}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
