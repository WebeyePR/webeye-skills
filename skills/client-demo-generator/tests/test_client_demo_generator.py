#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
client-demo-generator 技能单元测试套件 (v3.0.0)

测试覆盖：
1. 催收数据中心等多行业真实种子数据生成与主外键/算术自洽校验。
2. 清爽浅色 SaaS Web Demo 脚手架生成与 9 项质量审计全通过。
3. 零废话噪音门禁拦截测试（注入 WF01 / 路演剧本 必须被拦截）。
4. 未定义事件处理函数拦截测试（注入未定义 onclick 函数必须被拦截）。
"""

import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_demo_quality import audit_demo_directory
from scaffold_web_demo import scaffold_demo
from synthesize_demo_data import generate_dataset


class TestClientDemoGeneratorV3(unittest.TestCase):
    """测试 client-demo-generator v3.0.0 核心生成与审计能力"""

    def test_generate_collection_datacenter_dataset(self) -> None:
        """验证催收数据中心种子数据结构完整、算术自洽且无噪音"""
        payload = generate_dataset(client_name="测试企业", industry="collection-datacenter", rows=36)
        self.assertEqual(payload["meta"]["schema_version"], "3.0.0")
        self.assertGreaterEqual(len(payload["projects"]), 4)
        self.assertGreaterEqual(len(payload["ingestion_batches"]), 6)
        self.assertEqual(len(payload["cases"]), 36)
        self.assertGreaterEqual(len(payload["compliance_reviews"]), 6)
        self.assertGreaterEqual(len(payload["reconciliations"]), 6)
        self.assertGreaterEqual(len(payload["reports"]), 6)
        self.assertGreaterEqual(len(payload["historical_archives"]), 4)
        self.assertGreaterEqual(len(payload["due_diligence_tasks"]), 3)
        self.assertGreaterEqual(len(payload["rule_configs"]), 5)

        project_ids = {p["project_id"] for p in payload["projects"]}
        for case in payload["cases"]:
            self.assertIn(case["project_id"], project_ids)
            self.assertGreaterEqual(case["total_debt_amount"], case["principal_amount"])

    def test_scaffold_and_audit_clean_pass(self) -> None:
        """验证生成的 Web Demo 100% 通过 9 项质量与零噪音审计"""
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "test-enterprise-demo"
            scaffold_demo(
                client_name="测试企业",
                industry="collection-datacenter",
                rows=32,
                output_dir=out_dir,
            )
            passed, results = audit_demo_directory(out_dir)
            failed_items = [r for r in results if not r["passed"]]
            self.assertTrue(passed, f"审计未通过项: {failed_items}")
            self.assertFalse((out_dir / "PITCH_PLAYBOOK.md").exists())

    def test_audit_blocks_prd_codes_and_sales_pitch_noise(self) -> None:
        """验证一旦页面混入 WF01 或路演话术噪音，审计器立即拦截"""
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "noisy-demo"
            scaffold_demo(
                client_name="测试客户",
                industry="collection-datacenter",
                rows=28,
                output_dir=out_dir,
            )
            index_path = out_dir / "index.html"
            original = index_path.read_text(encoding="utf-8")
            index_path.write_text(original + "\n<!-- WF01 路演剧本 演示话术 -->", encoding="utf-8")

            passed, results = audit_demo_directory(out_dir)
            self.assertFalse(passed)
            noise_check = next(r for r in results if "Zero-Noise" in r["check"])
            self.assertFalse(noise_check["passed"])

    def test_audit_blocks_missing_onclick_handler(self) -> None:
        """验证一旦页面存在未定义的 onclick 函数调用，审计器立即拦截"""
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "broken-handler-demo"
            scaffold_demo(
                client_name="测试客户",
                industry="collection-datacenter",
                rows=28,
                output_dir=out_dir,
            )
            index_path = out_dir / "index.html"
            original = index_path.read_text(encoding="utf-8")
            index_path.write_text(
                original.replace("</body>", '<button onclick="nonExistentHandler123()">坏按钮</button></body>'),
                encoding="utf-8",
            )

            passed, results = audit_demo_directory(out_dir)
            self.assertFalse(passed)
            handler_check = next(r for r in results if "事件函数绑定" in r["check"])
            self.assertFalse(handler_check["passed"])


if __name__ == "__main__":
    unittest.main()
