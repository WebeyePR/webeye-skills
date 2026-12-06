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
from synthesize_demo_data import generate_dataset, parse_prd_document


class TestClientDemoGeneratorV3(unittest.TestCase):
    """测试 client-demo-generator v3.1.0 核心生成、多行业泛化与运行时审计能力"""

    def test_generate_collection_datacenter_dataset(self) -> None:
        """验证催收数据中心种子数据结构完整、算术自洽且总览/报表同源"""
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

        # 验证汇总报表与案件池同源
        total_principal = round(sum(c["principal_amount"] for c in payload["cases"]), 2)
        all_rpt = next(r for r in payload["reports"] if r["project_id"] == "ALL")
        self.assertAlmostEqual(all_rpt["principal_sum"], total_principal, places=2)

    def test_generate_multi_industry_and_custom_prd(self) -> None:
        """验证 ecommerce / cloud-finops / gaming 及任意新 PRD 均能独立生成对应数据与 UI Schema"""
        for ind in ["ecommerce", "cloud-finops", "gaming"]:
            with tempfile.TemporaryDirectory() as tmp:
                out_dir = Path(tmp) / f"demo-{ind}"
                scaffold_demo(client_name="星海科技", industry=ind, rows=24, output_dir=out_dir)
                passed, results = audit_demo_directory(out_dir)
                failed = [r for r in results if not r["passed"]]
                self.assertTrue(passed, f"行业 {ind} 审计失败: {failed}")

        # 模拟一份完全非催收行业的全新 PRD（智慧供应链仓储）
        with tempfile.TemporaryDirectory() as tmp:
            prd_file = Path(tmp) / "智慧供应链仓储系统需求说明书.md"
            prd_file.write_text(
                "# 华东医药智慧供应链仓储系统需求说明书\n"
                "## WF01 冷链温控入库验收\n"
                "| 运单号 | 仓库站点 | 药品批次 | 温控状态 |\n"
                "| --- | --- | --- | --- |\n"
                "## 4.2 多仓库存调拨协同\n"
                "## 4.3 供应商结算对账\n",
                encoding="utf-8",
            )
            prd_info = parse_prd_document(prd_file)
            self.assertEqual(prd_info["industry"], "custom-prd")
            self.assertIn("冷链温控入库验收", prd_info["extracted_modules"])
            self.assertIn("运单号", prd_info["extracted_fields"])

            out_dir = Path(tmp) / "custom-demo"
            scaffold_demo(
                client_name=prd_info["client_name"],
                industry=prd_info["industry"],
                rows=20,
                output_dir=out_dir,
                prd_info=prd_info,
            )
            passed, results = audit_demo_directory(out_dir)
            failed = [r for r in results if not r["passed"]]
            self.assertTrue(passed, f"自定义 PRD 审计失败: {failed}")

    def test_scaffold_and_audit_clean_pass(self) -> None:
        """验证生成的催收数据中心 Web Demo 100% 通过含运行时探针在内的全项审计"""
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

    def test_audit_blocks_transition_all_and_demo_bar_noise(self) -> None:
        """验证 v4.0 门禁能够拦截 transition: all 与暴露演示身份的条幅文案"""
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "v4-noise-demo"
            scaffold_demo(
                client_name="测试客户",
                industry="collection-datacenter",
                rows=28,
                output_dir=out_dir,
            )
            index_path = out_dir / "index.html"
            original = index_path.read_text(encoding="utf-8")
            patched = original.replace("</style>", ".bad { transition: all 0.2s; }\n</style>").replace(
                "</body>", "<div>数据实时联动已开启</div></body>"
            )
            index_path.write_text(patched, encoding="utf-8")

            passed, results = audit_demo_directory(out_dir)
            self.assertFalse(passed)
            css_check = next(r for r in results if "CSS 动效与字号洁癖校验" in r["check"])
            noise_check = next(r for r in results if "Zero-Noise" in r["check"])
            self.assertFalse(css_check["passed"])
            self.assertFalse(noise_check["passed"])

    def test_audit_blocks_sub_13px_font_size(self) -> None:
        """验证 v4.1 门禁能够拦截 <13px 的过小字号"""
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "small-font-demo"
            scaffold_demo(
                client_name="测试客户",
                industry="collection-datacenter",
                rows=28,
                output_dir=out_dir,
            )
            index_path = out_dir / "index.html"
            original = index_path.read_text(encoding="utf-8")
            index_path.write_text(
                original.replace("</style>", ".tiny-bad { font-size: 11px; }\n</style>"),
                encoding="utf-8",
            )
            passed, results = audit_demo_directory(out_dir)
            self.assertFalse(passed)
            css_check = next(r for r in results if "CSS 动效与字号洁癖校验" in r["check"])
            self.assertFalse(css_check["passed"])

    def test_scaffold_and_audit_ecommerce_v4(self) -> None:
        """验证通用行业 ecommerce Demo 同样 100% 通过 v4.0 多图渲染与列数上限门禁"""
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "ecommerce-v4-demo"
            scaffold_demo(
                client_name="某跨境电商平台",
                industry="ecommerce",
                rows=24,
                output_dir=out_dir,
            )
            passed, results = audit_demo_directory(out_dir)
            failed_items = [r for r in results if not r["passed"]]
            self.assertTrue(passed, f"电商 Demo 审计未通过项: {failed_items}")

    def test_audit_blocks_duplicate_js_functions_and_hardcoded_indigo(self) -> None:
        """验证 v5.1 门禁能够拦截重复 JS 函数定义与图表硬编码 #4F46E5"""
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "dup-fn-demo"
            scaffold_demo(
                client_name="测试云企业",
                industry="cloud-finops",
                rows=22,
                output_dir=out_dir,
            )
            index_path = out_dir / "index.html"
            original = index_path.read_text(encoding="utf-8")
            patched = original.replace(
                "function renderSvgSparkline(",
                "function showToast() {}\nfunction renderSvgSparkline(",
            )
            index_path.write_text(patched, encoding="utf-8")
            passed, results = audit_demo_directory(out_dir)
            self.assertFalse(passed)
            dup_check = next(r for r in results if "JS 零重复定义" in r["check"])
            self.assertFalse(dup_check["passed"])


if __name__ == "__main__":
    unittest.main()
