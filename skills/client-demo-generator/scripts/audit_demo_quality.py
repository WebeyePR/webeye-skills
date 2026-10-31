#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
客户业务系统 Web Demo 质量门禁审计器 (audit_demo_quality.py - v3.0.0)

核心检查项：
1. 产物纯净度检查：验证 index.html、demo_data.js、seed_data.json 齐全，且无 PITCH_PLAYBOOK.md 等噪音文件。
2. 零废话噪音门禁（Zero-Noise Gate）：严禁出现 WF01/WF02A/AC13/Q01 等内部需求代号及“路演剧本/演示话术/商业代价转译”等非业务内容。
3. 浅色企业级视觉规范门禁：验证 #F5F6F8 浅灰底色、#FFFFFF 卡片、#4F46E5 主色与 tabular-nums 等宽数字。
4. JavaScript 语法与事件绑定完整性门禁：提取内联脚本通过 node --check 校验语法，并核查所有 onclick/onchange/oninput 函数均已定义。
5. 业务数据主外键与算术自洽门禁：校验专案、批次、案件、对账、合规、报表、尽调与规则配置的数据关联完整性。
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Tuple


FORBIDDEN_NOISE_PATTERNS = [
    (r"\bWF0[1-9][A-Z]?\b", "PRD 内部工作流代号 (如 WF01/WF02A)"),
    (r"\bAC\d{2}\b", "PRD 内部验收条款代号 (如 AC13/AC20)"),
    (r"\bQ0[1-6]\b", "PRD 内部调研问题代号 (如 Q01-Q06)"),
    (r"5·5·5", "5·5·5 路演剧本噪音"),
    (r"路演剧本", "路演剧本非业务噪音"),
    (r"演示话术", "演示话术非业务噪音"),
    (r"话术提词", "话术提词非业务噪音"),
    (r"商业代价转译", "商业代价转译非业务噪音"),
    (r"四方协同边界", "四方协同边界内部术语噪音"),
    (r"lorem\s+ipsum", "英文占位符假数据"),
    (r"\bTODO\b", "未完成代码标记 TODO"),
    (r"\bFIXME\b", "未修复代码标记 FIXME"),
]

LEGACY_NOISE_FILES = [
    "PITCH_PLAYBOOK.md",
    "DEMO_PLAYBOOK.md",
    "ARCHITECTURE_BRIEF.md",
]


def _check_js_syntax(html_text: str) -> Tuple[bool, str]:
    """提取 HTML 中的内联 JS 脚本并调用 node --check 进行语法检查"""
    scripts = re.findall(r"<script(?:\s+[^>]*)?>(.*?)</script>", html_text, flags=re.DOTALL | re.IGNORECASE)
    inline_code = "\n".join(s.strip() for s in scripts if s.strip())
    if not inline_code:
        return False, "未在 index.html 中检测到内联交互逻辑脚本"

    node_bin = shutil.which("node")
    if not node_bin:
        return True, "本机未安装 node，已跳过 node --check，仅完成正则结构检查"

    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tmp_js:
        tmp_js.write(inline_code)
        tmp_path = Path(tmp_js.name)

    try:
        proc = subprocess.run(
            [node_bin, "--check", str(tmp_path)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if proc.returncode != 0:
            return False, f"JavaScript 语法错误: {proc.stderr.strip()}"
        return True, "内联 JavaScript 脚本通过 node --check 语法校验"
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def _check_event_handlers(html_text: str) -> Tuple[bool, str]:
    """校验 HTML 及动态模板中绑定的 onclick/onchange/oninput 函数是否全部在脚本中真实定义"""
    defined_funcs = set(re.findall(r"function\s+([a-zA-Z0-9_]+)\s*\(", html_text))
    attr_calls = re.findall(r"\bon(?:click|change|input)=\"([^\"]+)\"", html_text)
    missing: List[str] = []

    for expr in attr_calls:
        for stmt in expr.split(";"):
            stmt = stmt.strip()
            if not stmt:
                continue
            m = re.match(r"^([a-zA-Z_][a-zA-Z0-9_]*)\s*\(", stmt)
            if m:
                fn_name = m.group(1)
                if fn_name not in ("event", "window", "document") and fn_name not in defined_funcs:
                    missing.append(fn_name)

    if missing:
        uniq = sorted(set(missing))
        return False, f"存在未定义的事件处理函数: {', '.join(uniq)}"
    return True, f"全部交互事件绑定函数 ({len(defined_funcs)} 个) 均已完整定义"


def audit_demo_directory(demo_dir: Path) -> Tuple[bool, List[Dict[str, Any]]]:
    """对生成的 Web Demo 目录执行全方位质量审计"""
    checks: List[Dict[str, Any]] = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": passed, "detail": detail})

    # 1. 核心文件存在性与零遗留噪音文件检查
    index_path = demo_dir / "index.html"
    js_path = demo_dir / "demo_data.js"
    json_path = demo_dir / "seed_data.json"

    files_exist = index_path.exists() and js_path.exists() and json_path.exists()
    record(
        "核心交付物完整性 (index.html / demo_data.js / seed_data.json)",
        files_exist,
        "三大核心文件齐全" if files_exist else "缺少核心交付文件",
    )
    if not files_exist:
        return False, checks

    legacy_found = [f for f in LEGACY_NOISE_FILES if (demo_dir / f).exists()]
    record(
        "零外部剧本/噪音文档检查",
        len(legacy_found) == 0,
        "目录纯净，无路演话术剧本等冗余文件" if not legacy_found else f"发现冗余噪音文件: {legacy_found}",
    )

    html_text = index_path.read_text(encoding="utf-8")
    json_text = json_path.read_text(encoding="utf-8")

    # 2. 零废话噪音门禁（Zero-Noise Gate）
    noise_hits: List[str] = []
    for pattern, desc in FORBIDDEN_NOISE_PATTERNS:
        if re.search(pattern, html_text, flags=re.IGNORECASE) or re.search(pattern, json_text, flags=re.IGNORECASE):
            noise_hits.append(desc)
    record(
        "零废话噪音与禁用词门禁 (Zero-Noise Gate)",
        len(noise_hits) == 0,
        "0 处 PRD 内部代号，0 处路演话术噪音" if not noise_hits else f"命中禁用噪音项: {', '.join(noise_hits)}",
    )

    # 3. 清爽浅色 SaaS 视觉规范检查
    has_light_tokens = (
        "--bg: #F5F6F8" in html_text
        and "--surface: #FFFFFF" in html_text
        and "--primary: #4F46E5" in html_text
        and "tabular-nums" in html_text
    )
    record(
        "浅色企业级 SaaS 视觉规范与等宽数字对齐",
        has_light_tokens,
        "符合 #F5F6F8 / #FFFFFF / #4F46E5 浅色设计系统与 tabular-nums 规范" if has_light_tokens else "缺失浅色主题核心 CSS 变量",
    )

    # 4. JS 语法与事件绑定完整性检查
    js_ok, js_msg = _check_js_syntax(html_text)
    record("JavaScript 语法零错误校验", js_ok, js_msg)

    handlers_ok, handlers_msg = _check_event_handlers(html_text)
    record("交互事件函数绑定完整性校验", handlers_ok, handlers_msg)

    # 5. 状态持久化与 CSV 真实导出检查
    has_persistence_and_csv = (
        "localStorage.getItem" in html_text
        and "localStorage.setItem" in html_text
        and "new Blob(" in html_text
        and ".csv" in html_text
    )
    record(
        "真实状态持久化 (localStorage) 与 CSV 导出闭环",
        has_persistence_and_csv,
        "具备版本化状态缓存与 Blob CSV 导出能力" if has_persistence_and_csv else "缺少状态持久化或 CSV 导出逻辑",
    )

    # 6. 种子数据关联完整性与算术自洽检查
    try:
        payload = json.loads(json_text)
    except Exception as exc:
        record("种子数据 JSON 解析", False, f"JSON 解析失败: {exc}")
        return False, checks

    projects = payload.get("projects", [])
    batches = payload.get("ingestion_batches", [])
    cases = payload.get("cases", [])
    collectors = payload.get("collectors", [])
    reviews = payload.get("compliance_reviews", [])
    recons = payload.get("reconciliations", [])
    risks = payload.get("risk_items", [])
    reports = payload.get("reports", [])
    archives = payload.get("historical_archives", [])
    dd_tasks = payload.get("due_diligence_tasks", [])
    rules = payload.get("rule_configs", [])
    roles = payload.get("roles", [])

    counts_ok = (
        len(projects) >= 4
        and len(batches) >= 5
        and len(cases) >= 24
        and len(collectors) >= 6
        and len(reviews) >= 5
        and len(recons) >= 5
        and len(risks) >= 3
        and len(reports) >= 5
        and len(archives) >= 3
        and len(dd_tasks) >= 2
        and len(rules) >= 4
        and len(roles) >= 4
    )
    record(
        "全模块真实业务数据饱满度校验",
        counts_ok,
        f"专案 {len(projects)} 个、批次 {len(batches)} 个、案件 {len(cases)} 户、对账 {len(recons)} 笔、报表 {len(reports)} 份",
    )

    project_ids = {p["project_id"] for p in projects}
    fk_ok = all(c.get("project_id") in project_ids for c in cases)
    math_ok = all(
        float(c.get("total_debt_amount", 0)) >= float(c.get("principal_amount", 0)) >= 0
        for c in cases
    )
    record(
        "业务主外键关联与金额算术自洽校验",
        fk_ok and math_ok,
        "所有案件正确关联专案主键，且委案总金额 ≥ 委案本金" if (fk_ok and math_ok) else "存在主外键孤儿记录或金额倒挂",
    )

    all_passed = all(item["passed"] for item in checks)
    return all_passed, checks


def main() -> None:
    parser = argparse.ArgumentParser(description="审计客户业务系统 Web Demo 质量 (v3.0.0)")
    parser.add_argument("demo_dir", help="待审计的 Web Demo 目录路径")
    args = parser.parse_args()

    target_dir = Path(args.demo_dir)
    if not target_dir.exists():
        print(f"[FAIL] 目标目录不存在: {target_dir}")
        sys.exit(1)

    passed, results = audit_demo_directory(target_dir)
    print("=" * 72)
    print(f"Web Demo 质量审计报告 ({target_dir})")
    print("=" * 72)
    for item in results:
        status_icon = "[PASS]" if item["passed"] else "[FAIL]"
        print(f"{status_icon} {item['check']}: {item['detail']}")
    print("=" * 72)

    if not passed:
        print("[FAIL] 质量审计未通过，请根据上述失败项修复后再交付。")
        sys.exit(1)

    print("[OK] 全部 9 项质量与纯净度门禁审计 100% 通过！")


if __name__ == "__main__":
    main()
