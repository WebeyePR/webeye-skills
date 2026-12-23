#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""google-course-automator 纯逻辑单元测试（不依赖真实浏览器与外部 cdp.py）。"""
import os
import sys
import types
import unittest
from datetime import date, timedelta

SCRIPTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts'))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

# 注入最小 CDPClient stub，确保在未安装 browser-automation-cdp 的环境也能测试纯逻辑
if 'cdp' not in sys.modules:
    stub = types.ModuleType('cdp')

    class _FakeCDPClient:
        def __init__(self, *args, **kwargs):
            pass

    stub.CDPClient = _FakeCDPClient
    sys.modules['cdp'] = stub

import gca
import lab_helper
import quiz_solve


class TestGcaLogic(unittest.TestCase):
    def test_resolve_origin_and_absurl(self):
        self.assertEqual(
            gca.resolve_origin('https://partner.skills.google/paths/85?locale=zh'),
            'https://partner.skills.google',
        )
        self.assertEqual(
            gca.absurl('/paths/85/course_templates/53', 'https://partner.skills.google/paths/85'),
            'https://partner.skills.google/paths/85/course_templates/53',
        )
        self.assertEqual(
            gca.absurl('https://www.skills.google/paths/11', 'https://partner.skills.google/paths/85'),
            'https://www.skills.google/paths/11',
        )
        self.assertEqual(gca.resolve_origin('invalid-url'), gca.BASE)

    def test_normalize_act_key(self):
        a1 = {'href': '/paths/11/course_sessions/123/video/456?locale=zh', 'title': 'Video A'}
        a2 = {'href': '/paths/11/course_sessions/123/video/456?locale=en', 'title': 'Video A'}
        a3 = {'href': '/paths/11/course_sessions/123/video/789?locale=zh', 'title': 'Video A'}
        self.assertEqual(gca.normalize_act_key(a1), gca.normalize_act_key(a2))
        self.assertNotEqual(gca.normalize_act_key(a1), gca.normalize_act_key(a3))
        self.assertEqual(gca.normalize_act_key({'title': 'Fallback'}), 'Fallback')

    def test_href_course_ids(self):
        self.assertEqual(
            gca._href_course_ids('/paths/11/course_templates/648/labs/613022'),
            {'648'},
        )
        self.assertEqual(
            gca._href_course_ids('/paths/11/course_sessions/41484246/labs/123'),
            {'41484246'},
        )

    def test_days_until(self):
        future = (date.today() + timedelta(days=10)).isoformat()
        past = (date.today() - timedelta(days=3)).isoformat()
        self.assertEqual(gca._days_until(future), 10)
        self.assertEqual(gca._days_until(past), -3)
        self.assertIsNone(gca._days_until(''))

    def test_parse_creds_filters_region_and_project_number(self):
        vals = [
            '123456789012',
            'us-central1',
            'student-01-abcd1234@qwiklabs.net',
            'qwiklabs-gcp-01-deadbeef',
            'AbCd1234EfGh',
        ]
        parsed = lab_helper.parse_creds(vals)
        self.assertEqual(parsed['email'], 'student-01-abcd1234@qwiklabs.net')
        self.assertEqual(parsed['project'], 'qwiklabs-gcp-01-deadbeef')
        self.assertEqual(parsed['password'], 'AbCd1234EfGh')

    def test_poll_quiz_result_waits_until_ready(self):
        calls = {'n': 0}

        def fake_ev(c, expr, default=None):
            if expr == gca.HAS_RESULT_READY_JS:
                calls['n'] += 1
                return calls['n'] >= 2
            return default

        def fake_evj(c, expr, default=None):
            if expr == gca.RESULT_JS:
                return ['Your score: 100%', 'Congratulations!']
            return default

        orig_ev, orig_evj = gca.ev, gca.evj
        try:
            gca.ev, gca.evj = fake_ev, fake_evj
            res = gca.poll_quiz_result(None, timeout=1.0, interval=0.05)
        finally:
            gca.ev, gca.evj = orig_ev, orig_evj

        self.assertGreaterEqual(calls['n'], 2)
        self.assertIn('Your score: 100%', res)

    def test_quiz_solve_is_importable_and_exports_helpers(self):
        # quiz_solve 顶层不再读取 sys.argv，可以安全 import
        self.assertTrue(callable(quiz_solve.main))
        self.assertIn('input[type=radio],input[type=checkbox]', quiz_solve.IS_ON_FN)
        self.assertIn('want.length>=12', quiz_solve.MATCH_OPT_FN)


if __name__ == '__main__':
    unittest.main()
