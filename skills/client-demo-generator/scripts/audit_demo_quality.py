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
    (r"数据实时联动已开启", "自我表扬式演示条幅噪音"),
    (r"重置演示数据", "暴露演示身份的按钮文案噪音"),
    (r"实时联动演示", "暴露演示身份的说明文案噪音"),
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


def _check_runtime_linkage(html_text: str, js_path: Path, industry: str) -> Tuple[bool, str]:
    """使用 Node.js 沙箱实际加载前端脚本与种子数据，验证状态机真联动而非静态假数据"""
    node_bin = shutil.which("node")
    if not node_bin:
        return True, "本机未安装 node，跳过运行时状态机探针"

    scripts = re.findall(r"<script(?:\s+[^>]*)?>(.*?)</script>", html_text, flags=re.DOTALL | re.IGNORECASE)
    inline_code = "\n".join(s.strip() for s in scripts if s.strip())
    if not inline_code:
        return False, "无法提取内联脚本进行运行时验证"

    runner_js = """
const fs = require("fs");
const vm = require("vm");

const seedCode = fs.readFileSync(process.argv[2], "utf8");
const appCode = fs.readFileSync(process.argv[3], "utf8");
const industry = process.argv[4];

const storage = {};
const dummyEl = () => ({
  textContent: "", innerHTML: "", value: "", placeholder: "", title: "",
  classList: { add: () => {}, remove: () => {}, toggle: () => {} },
  appendChild: () => {}, removeChild: () => {}, click: () => {}
});

const sandbox = {
  console, JSON, Math, Date, Number, String, Array, Object, Boolean, RegExp, Error,
  setTimeout: () => {}, clearTimeout: () => {},
  addEventListener: () => {},
  Blob: function(parts) { this.parts = parts; },
  URL: { createObjectURL: () => "blob:ok", revokeObjectURL: () => {} },
  localStorage: {
    getItem: (k) => storage[k] || null,
    setItem: (k, v) => { storage[k] = String(v); },
    removeItem: (k) => { delete storage[k]; }
  },
  document: {
    getElementById: () => dummyEl(),
    querySelectorAll: () => [],
    createElement: () => dummyEl(),
    body: { appendChild: () => {}, removeChild: () => {} }
  }
};
sandbox.window = sandbox;

const ctx = vm.createContext(sandbox);
vm.runInContext(seedCode + "\\n" + appCode, ctx);
vm.runInContext(`
loadInitialState();
if ("${industry}" === "collection-datacenter") {
  const htmlOverview = renderOverviewModule();
  const svgCount = htmlOverview.split("<svg").length - 1;
  if (svgCount < 2 || !htmlOverview.includes("pagination-bar")) {
    throw new Error("总览视图 SVG 图表数量不足 2 个或缺失分页组件 (当前 SVG: " + svgCount + ")");
  }
  const thMatch = htmlOverview.match(new RegExp("<thead><tr>(.*?)</tr></thead>"));
  if (thMatch) {
    const thCount = thMatch[1].split("<th").length - 1;
    if (thCount > 7) {
      throw new Error("总览主表列数超过 7 列上限 (当前: " + thCount + " 列)");
    }
  }
  const beforeCases = appState.data.cases.length;
  approveBatchIngestion("BAT-20261025-02");
  if (appState.data.cases.length <= beforeCases) {
    throw new Error("批次确认入库未真实新增案件到 cases 池");
  }
  const beforeRisks = appState.data.risk_items.length;
  decideCompliance("CMP-20261025-02", "确认违规");
  if (appState.data.risk_items.length <= beforeRisks) {
    throw new Error("合规确认违规未真实生成风险跟进单");
  }
  resolveReconciliation("REC-20261025-01");
  const rpt = appState.data.reports.find(r => r.report_id === "RPT-20261025-01");
  if (!rpt || rpt.publish_status === "存在未决差异阻断") {
    throw new Error("对账裁定后未自动解除报表阻断状态");
  }
  const queueAfter = renderPendingQueueList();
  if (typeof queueAfter !== "string" || queueAfter.length === 0) {
    throw new Error("待办队列渲染异常");
  }
  appState.searchKeyword = "__NO_MATCH_999__";
  const emptyOverview = renderOverviewModule();
  appState.searchKeyword = "";
  if (!emptyOverview.includes("empty-state")) {
    throw new Error("总览视图在空搜索状态下缺失 empty-state 空状态引导");
  }
} else {
  const htmlGen = renderGenericIndustryModule();
  const svgCount = htmlGen.split("<svg").length - 1;
  if (svgCount < 2 || !htmlGen.includes("pagination-bar")) {
    throw new Error("通用行业视图 SVG 图表数量不足 2 个或缺失分页组件 (当前 SVG: " + svgCount + ")");
  }
  const thMatch = htmlGen.match(new RegExp("<thead><tr>(.*?)</tr></thead>"));
  if (thMatch) {
    const thCount = thMatch[1].split("<th").length - 1;
    if (thCount > 7) {
      throw new Error("通用行业主表列数超过 7 列上限 (当前: " + thCount + " 列)");
    }
  }
  appState.activeModule = "reconcile";
  const htmlRecon = renderGenericIndustryModule();
  if (!htmlRecon.includes("<svg")) {
    throw new Error("通用行业对账视图缺失差异分布图表");
  }
  appState.activeModule = "rules";
  const htmlRules = renderGenericIndustryModule();
  if (!htmlRules.includes("openGenericProjectRuleDrawer")) {
    throw new Error("通用行业规则视图缺失规则详情抽屉交互");
  }
  appState.activeModule = "overview";
  appState.searchKeyword = "__NO_MATCH_999__";
  const emptyGen = renderGenericIndustryModule();
  appState.searchKeyword = "";
  if (!emptyGen.includes("empty-state")) {
    throw new Error("通用行业在空搜索状态下缺失 empty-state 空状态引导");
  }
  const target = appState.data.records.find(r => String(r.status).indexOf("已") !== 0);
  if (target) {
    approveGenericRecord(target.record_id);
    if (target.status !== "已核验生效") {
      throw new Error("通用单据核验操作未更新状态");
    }
  }
}
`, ctx);
console.log("RUNTIME_LINKAGE_OK");
"""
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as f_app, \
         tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as f_run:
        f_app.write(inline_code)
        f_run.write(runner_js)
        app_path = Path(f_app.name)
        run_path = Path(f_run.name)

    try:
        proc = subprocess.run(
            [node_bin, str(run_path), str(js_path), str(app_path), industry],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if proc.returncode != 0 or "RUNTIME_LINKAGE_OK" not in proc.stdout:
            err = (proc.stderr or proc.stdout).strip()
            return False, f"运行时状态机联动测试失败: {err}"
        return True, "Node.js 沙箱运行时真联动探针通过（含入库、合规、对账与图表渲染校验）"
    finally:
        if app_path.exists():
            app_path.unlink()
        if run_path.exists():
            run_path.unlink()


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

    # 3. 清爽浅色 SaaS 视觉规范与主题色/三字号令牌检查
    has_primary_token = bool(re.search(r"--primary:\s*#[0-9A-Fa-f]{6}", html_text))
    has_type_scale = (
        "--text-heading:" in html_text
        and "--text-body:" in html_text
        and "--text-sm:" in html_text
    )
    has_light_tokens = (
        "--bg: #F5F6F8" in html_text
        and "--surface: #FFFFFF" in html_text
        and has_primary_token
        and has_type_scale
        and "tabular-nums" in html_text
    )
    record(
        "浅色企业级 SaaS 视觉规范与等宽数字对齐",
        has_light_tokens,
        "符合 #F5F6F8 / #FFFFFF 浅色背景、行业主题色、三字号令牌与 tabular-nums 规范"
        if has_light_tokens
        else "缺失浅色主题、三字号令牌或等宽数字核心 CSS 变量",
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

    # 6. 种子数据关联完整性与算术自洽检查（按行业区分校验规则）
    try:
        payload = json.loads(json_text)
    except Exception as exc:
        record("种子数据 JSON 解析", False, f"JSON 解析失败: {exc}")
        return False, checks

    industry = payload.get("meta", {}).get("industry", "collection-datacenter")
    projects = payload.get("projects", [])
    project_ids = {p["project_id"] for p in projects}

    if industry == "collection-datacenter":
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

        fk_ok = all(c.get("project_id") in project_ids for c in cases)
        math_ok = all(
            float(c.get("total_debt_amount", 0)) >= float(c.get("principal_amount", 0)) >= 0
            for c in cases
        )
        # 校验总览案件总额与汇总月报同源一致
        sum_principal = round(sum(float(c.get("principal_amount", 0)) for c in cases), 2)
        all_rpt = next((rp for rp in reports if rp.get("project_id") == "ALL"), None)
        report_sync_ok = all_rpt is not None and abs(float(all_rpt.get("principal_sum", 0)) - sum_principal) < 1.0
        record(
            "业务主外键关联、金额算术自洽与总览/报表同源校验",
            fk_ok and math_ok and report_sync_ok,
            "所有案件正确关联专案主键、委案总金额 ≥ 委案本金且汇总报表与案件池同源一致"
            if (fk_ok and math_ok and report_sync_ok)
            else "存在主外键孤儿记录、金额倒挂或总览与报表数值割裂",
        )
    else:
        records = payload.get("records", [])
        ui_schema = payload.get("ui_schema", {})
        roles = payload.get("roles", [])
        schema_ok = (
            len(projects) >= 3
            and len(records) >= 20
            and len(roles) >= 3
            and len(ui_schema.get("modules", [])) >= 3
            and len(ui_schema.get("kpis", [])) >= 4
            and len(ui_schema.get("columns", [])) >= 6
        )
        record(
            "通用多行业 Schema 与数据饱满度校验",
            schema_ok,
            f"行业 {industry}：条线 {len(projects)} 个、业务明细 {len(records)} 条、模块 {len(ui_schema.get('modules', []))} 个",
        )
        fk_ok = all(r.get("project_id") in project_ids for r in records)
        math_ok = all(float(r.get("metric_primary", 0)) >= 0 for r in records)
        record(
            "通用行业主外键与数值合法性校验",
            fk_ok and math_ok,
            "所有业务单据正确关联条线主键且数值合法" if (fk_ok and math_ok) else "存在外键孤儿记录或非法负数",
        )

    # 7. CSS 动效与字号洁癖校验 (v4.1)
    styles = re.findall(r"<style(?:\s+[^>]*)?>(.*?)</style>", html_text, flags=re.DOTALL | re.IGNORECASE)
    style_code = "\n".join(styles)
    has_transition_all = bool(re.search(r"transition\s*:\s*all\b", style_code, flags=re.IGNORECASE))
    has_reduced_motion = bool(re.search(r"prefers-reduced-motion\s*:\s*reduce", style_code, flags=re.IGNORECASE))
    small_font_hits = re.findall(r"font-size\s*:\s*(?:1[0-2](?:\.\d+)?|[0-9](?:\.\d+)?)px", html_text, flags=re.IGNORECASE)
    record(
        "CSS 动效与字号洁癖校验 (禁止 transition: all / <13px 字号，支持 prefers-reduced-motion)",
        (not has_transition_all) and has_reduced_motion and (len(small_font_hits) == 0),
        "CSS 仅使用显式属性过渡、包含 prefers-reduced-motion 降级且零 <13px 过小字号"
        if ((not has_transition_all) and has_reduced_motion and (len(small_font_hits) == 0))
        else f"存在 transition: all ({has_transition_all})、缺失 prefers-reduced-motion ({not has_reduced_motion}) 或存在 <13px 字号 ({small_font_hits})",
    )

    # 8. JS 重复函数与 SVG 主题色/交互组件一致性校验 (v6.0)
    scripts = re.findall(r"<script(?:\s+[^>]*)?>(.*?)</script>", html_text, flags=re.DOTALL | re.IGNORECASE)
    inline_js = "\n".join(s for s in scripts if s.strip())
    fn_names = re.findall(r"^\s*function\s+([a-zA-Z0-9_]+)\s*\(", inline_js, flags=re.MULTILINE)
    dup_fns = sorted({fn for fn in fn_names if fn_names.count(fn) > 1})
    hardcoded_indigo_in_js = "#4F46E5" in inline_js.upper()
    has_v6_ux = (
        "showChartTooltip" in inline_js
        and "openCmdPalette" in inline_js
        and 'id="chartTooltip"' in html_text
    )
    record(
        "JS 零重复定义、图表主题色及 v6.0 交互组件校验",
        (len(dup_fns) == 0) and (not hardcoded_indigo_in_js) and has_v6_ux,
        "无重复 JS 函数、图表跟随 --primary 主题色且具备 Floating Tooltip 与 Cmd+K 面板"
        if ((len(dup_fns) == 0) and (not hardcoded_indigo_in_js) and has_v6_ux)
        else f"存在重复函数 ({dup_fns})、硬编码 #4F46E5 ({hardcoded_indigo_in_js}) 或缺失 v6.0 交互组件 ({has_v6_ux})",
    )

    # 9. Node.js 沙箱运行时真联动探针
    rt_ok, rt_msg = _check_runtime_linkage(html_text, js_path, industry)
    record("前端状态机真联动运行时探针", rt_ok, rt_msg)

    all_passed = all(item["passed"] for item in checks)
    return all_passed, checks


def main() -> None:
    parser = argparse.ArgumentParser(description="审计客户业务系统 Web Demo 质量 (v4.0.0)")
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

    print(f"[OK] 全部 {len(results)} 项质量与纯净度门禁审计 100% 通过！")


if __name__ == "__main__":
    main()
