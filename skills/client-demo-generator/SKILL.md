---
name: client-demo-generator
description: >
  面向客户方案演示与 PoC 验收交付场景，深度解析客户需求文档（PRD/业务流程图/样本表），自动构建清爽现代浅色 SaaS 风格、零废话噪音、含高关联真实业务数据与完整闭环交互的纯 Web 业务系统 Demo。
version: 6.1.0
author: Webeye CSBU Team
license: MIT
alwaysActive: false
status: 生产可用
complexity: 高
reusability: 高
category: 业务自动化
---

# 🚀 客户高保真业务系统 Demo 生成引擎 (client-demo-generator v6.0)

## 📌 1. 核心定位与设计哲学 (Core Philosophy)

本技能融合 Google Cloud `ge-demo-generator` 的「真实业务血缘数据 + 端到端闭环交互」、`gemini-frontend-design` 的「三字号克制排版 + 图多字少 + 零演示痕迹」以及现代一线 SaaS（Linear / Stripe / Vercel）的「非对称 Bento + 线性矢量图标 + 渐变面积图 + 0ms Floating Tooltip + `⌘K` 命令面板」标准，专门解决传统 AI 生成 Demo **“套固定单表模板”**、**“长段文字堆砌且表格过密”**或**“把 PRD 编号、销售话术、演示条幅全塞进网页导致不像真实软件”**的顽疾。

### 五大铁律 (Zero-Noise & Production-Grade Guardrails)
1. **🚫 严禁暴露 PRD 章节编号与内部测试代号**：
   - 网页导航、标题、表头、按钮必须 **100% 使用客户日常办公的真实业务语言**（例如：`工作台`、`资料入库`、`分案与合规`、`对账与风险`、`经营报表`、`历史尽调`）。
   - **绝对禁止**在 UI 上出现 `WF01`、`WF02A`、`AC13`、`Q01-Q06`、`Level 1/2/3` 等需求说明书内部编号。
2. **🚫 严禁注入销售话术、演示条幅与自嗨标语**：
   - **绝对禁止**在网页内塞入“5·5·5 赢单路演剧本”、“商业代价转译”、“数据实时联动已开启”、“重置演示数据”等暴露演戏感的非业务内容。
   - **角色权限切换与恢复初始快照**统一收拢至顶部导航右侧的真实 SaaS **账号头像弹窗 (Account Popover)**，页面主区仅保留上下文标题、项目筛选器、防抖搜索框、`⌘K` 快捷跳转与导出操作。
3. **📊 坚持“图多字少”、线性 SVG 图标与 5–7 列单行主表**：
   - **零系统 Emoji 与零大段说明文**：全面使用内置 `ICONS` 线性矢量 SVG 图标（15px/16px）；禁用模块顶部引导条（`.context-strip`）与卡片长句副标题。
   - **高质感原生 SVG 可视化 + 毛玻璃 Floating Tooltip**：每个核心视图标配 **2+ 个可交互联动 SVG 图表**（圆环图、圆角渐变分组柱图、横向对比条图、转化漏斗、带 30%→0% 透明渐变填充的面积折线与 KPI Sparkline），全面使用 `getThemePrimary()` 跟随行业主题色，悬停 0ms 弹出毛玻璃 `#chartTooltip` 浮层（取代原生 `<title>`）。
   - **主表严格 5–7 列且整行可点**：主表格单行截断，支持整行点击进入右侧滑出 **Drawer 抽屉**，筛选为空时展示友好的 `empty-state` 与「重置筛选与搜索」按钮。
4. **🎨 坚持一线 SaaS 空间层次与 CSS 洁癖**：
   - 遵循 [`references/clean-ui-design-system.md`](./references/clean-ui-design-system.md)：采用 **「顶部单行 Masthead 吸顶导航 + 全链路业务流水线视觉舞台 + 居中大留白工作区 (`1400px`) + Hairline 竖线分割指标带 + `1.42fr : 1fr` 非对称 Bento 布局」**。
   - 遵循 **90% 中性冷灰 + 10% 精准焦点** 视觉秩序：常规节点、辅助 Sparkline 与次级卡片竖条均采用低调冷灰（`#CBD5E1` / `#94A3B8`），仅在存在待处理/阻断瓶颈的流程节点与核心北极星指标上点亮主题色；图表采用柔雾透明度渐变（`0.82→0.52`）与 `16px` 轻量环形图，坚决杜绝红绿灯式高饱和撞色。
   - 卡片标题内置 `3.5px × 15px` 品牌色竖条锚点（`.card-title::before`）与轻弥散双层阴影；正文严格 **3 级字号体系**（`18px` / `14px` / `13px`，零 `< 13px` 过小字号），页标题 `20px`、KPI 数值 `26px`；严禁 `transition: all`，必须支持 `@media (prefers-reduced-motion: reduce)` 与 `390×844` 移动端适配。
5. **🔗 真实业务数据联动、快捷键与状态机闭环**：
   - 所有模块共享统一内存状态树与带版本自愈的 `localStorage` 持久化；支持 `⌘K / Ctrl+K` 全局命令面板（模块跳转、专案/角色切换、案件/单据直达）、`Escape` 逐层关闭浮层、中文 IME 输入法防抖搜索、切换角色/模块自动重置分页防错位，以及真实 `Blob` CSV 导出。

---

## ⚙️ 2. 标准作业链路 (Step-by-Step Workflow)

### Step 1: 深度阅读客户需求文档并提炼自然业务模块
1. 仔细阅读用户提供的需求说明书（PRD）、业务流程图或字段样本。
2. 将底层复杂工作流收敛提炼为 **4~6 个符合客户日常作业直觉的顶层业务模块**，绝不生搬硬套文档目录。
3. 提取客户行业真实的**资方/条线名称、核心单据字段、状态流转枚举、业务计算公式及典型异常场景**。

### Step 2: 合成高关联真实感业务数据 (`synthesize_demo_data.py`)
支持**直接解析需求文档 (`--prd`)** 或显式指定客户与行业模板（`collection-datacenter` / `ecommerce` / `cloud-finops` / `gaming` / `custom-prd`），生成 `demo_data.js` 与 `seed_data.json`：
```bash
python3 skills/client-demo-generator/scripts/synthesize_demo_data.py \
  --prd "<需求说明书.md路径>" \
  --rows 40 \
  --output-dir <目标输出目录>
```
（也可手动指定 `--client "<客户名称>" --industry <collection-datacenter|ecommerce|cloud-finops|gaming|custom-prd>`）
- **同源聚合与差异化主题**：所有报表、汇总 KPI 与图表均由明细层同源聚合计算，不同行业自动注入专属主题主色（如金融深海靛 `#1E40AF`、电商钴蓝 `#4F46E5`、云 FinOps 青蓝 `#0284C7`、游戏紫 `#7C3AED`、定制 `#0F766E`）。

### Step 3: 构建清爽浅色多模块 Web 演示系统 (`scaffold_web_demo.py`)
```bash
python3 skills/client-demo-generator/scripts/scaffold_web_demo.py \
  --prd "<需求说明书.md路径>" \
  --rows 40 \
  --output-dir <目标输出目录>
```
生成的 `<目标输出目录>` 仅保留干净纯粹的运行资产（支持 `file://` 离线双击打开）：
- `index.html`：零外部依赖的多模块 Web 业务系统（含 Masthead 导航、原生 SVG 图表与 Floating Tooltip、`⌘K` 命令面板、原件对照纠偏与动态 Schema 渲染）。
- `demo_data.js`：前端直接挂载的结构化业务数据载荷。
- `seed_data.json`：供接口或自动化校验探针读取的 JSON 数据源。

### Step 4: 执行 12 项质量与纯净度自动化审计 (`audit_demo_quality.py`)
在交付给用户前，**必须运行自动化质量探针**：
```bash
python3 skills/client-demo-generator/scripts/audit_demo_quality.py <目标输出目录>
```
探针将严格执行 **12 项检查**（任何一项不通过即阻断交付）：
1. 核心交付物完整性（`index.html` / `demo_data.js` / `seed_data.json`）与零冗余剧本文档。
2. 零废话噪音与禁用词门禁（严禁 `WF01`、`AC13`、`Q01`、`路演剧本`、`数据实时联动已开启` 等噪音）。
3. 浅色 SaaS 视觉令牌（`#F5F6F8` / `#FFFFFF` / `--primary` / 三字号令牌 / `tabular-nums`）。
4. `node --check` 内联 JS 零语法错误校验与全量事件绑定函数定义完整性校验。
5. `localStorage` 状态持久化与 `Blob` CSV 真实导出闭环。
6. 数据饱满度、主外键关联、金额算术自洽与总览/报表同源校验。
7. CSS 动效与字号洁癖门禁（严禁 `transition: all` 与 `< 13px` 过小字号，必须包含 `prefers-reduced-motion`）。
8. JS 零重复函数定义、图表动态跟随 `--primary`（严禁硬编码 `#4F46E5`）及 v6.0 组件（`#chartTooltip` / `showChartTooltip` / `openCmdPalette`）校验。
9. Node.js 沙箱运行时真联动探针（真实执行入库、合规、对账、通用子模块遍历、空搜索 `empty-state` 渲染与多图/列数检查）。

### Step 5: 启动本地服务预览或容器部署 (`check_and_serve.sh`)
```bash
bash skills/client-demo-generator/scripts/check_and_serve.sh --serve <目标输出目录>
```

---

## 🚫 3. 边界与安全红线 (Limits & Security)
- **严禁硬编码个人本地路径**：所有脚本与文档一律使用相对路径或环境变量。
- **严禁提交真实客户隐私数据与密钥**：演示数据必须为脱敏合成数据（如债务人姓名 `张*强`、手机号 `138****5920`），严禁包含真实身份证号或 API 密钥。
