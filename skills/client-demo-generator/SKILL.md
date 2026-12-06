---
name: client-demo-generator
description: >
  面向客户方案演示与 PoC 验收交付场景，深度解析客户需求文档（PRD/业务流程图/样本表），自动构建清爽现代浅色 SaaS 风格、零废话噪音、含高关联真实业务数据与完整闭环交互的纯 Web 业务系统 Demo。
version: 5.1.0
author: Webeye CSBU Team
license: MIT
alwaysActive: false
status: 生产可用
complexity: 高
reusability: 高
category: 业务自动化
---

# 🚀 客户高保真业务系统 Demo 生成引擎 (client-demo-generator v4.0)

## 📌 1. 核心定位与设计哲学 (Core Philosophy)

本技能融合 Google Cloud `ge-demo-generator` 的「真实业务血缘数据 + 端到端闭环交互」与 `gemini-frontend-design` 的「三字号克制排版 + 图多字少 + 零演示痕迹」标准，专门解决传统 AI 生成 Demo **“只会套固定单表模板”**、**“长段文字堆砌且表格过密”**或**“把 PRD 编号、销售话术、演示条幅全塞进网页导致不像真实软件”**的顽疾。

### 五大铁律 (Zero-Noise & Chart-First Guardrails)
1. **🚫 严禁暴露 PRD 章节编号与内部测试代号**：
   - 网页导航、标题、表头、按钮必须 **100% 使用客户日常办公的真实业务语言**（例如：`多源资料入库`、`分池分案与预演`、`作业合规复核`、`每日对账与风险`、`经营报表与发布`、`历史留存与尽调`）。
   - **绝对禁止**在 UI 上出现 `WF01`、`WF02A`、`AC13`、`Q01-Q06`、`Level 1/2/3` 等需求说明书内部编号。
2. **🚫 严禁注入销售话术、演示条幅与自嗨标语**：
   - **绝对禁止**在网页内塞入“5·5·5 赢单路演剧本”、“商业代价转译”、“数据实时联动已开启”、“重置演示数据”等暴露“演戏感”的非业务内容。
   - **角色权限切换与恢复初始状态**统一收拢至顶部导航右侧的真实 SaaS **账号头像弹窗 (Account Popover)**，页面主区仅保留上下文标题、项目筛选器、搜索框与导出操作。
3. **📊 坚持“图多字少”与 5–7 列单行主表 (Chart-First & Low-Density Tables)**：
   - **零大段说明文**：禁用模块顶部引导条（`.context-strip`）与卡片长句副标题（`.card-subtitle`），所有界面以**指标卡 + 原生 SVG 图表 + 精简表格**直接说话。
   - **全模块原生 SVG 可视化**：每个核心视图（总览及子模块）均标配 **2+ 个可点击联动的原生零依赖 SVG 图表**（圆环图 Donut、横向对比柱图 Bar、转化漏斗 Funnel、微趋势线 Sparkline），支持点击图表扇区/柱条直接过滤下方数据。
   - **主表严格控制在 5–7 列**：主表格单行截断（`white-space: nowrap` + ellipsis），次要长字段与完整明细统一收敛到右侧滑出 **Drawer 抽屉**中展示。
4. **🎨 坚持清爽现代浅色生产力美学与 CSS 洁癖 (Clean Light SaaS UI)**：
   - 遵循 [`references/clean-ui-design-system.md`](./references/clean-ui-design-system.md) 与 `gemini-frontend-design` 纪律：正文严格 **3 级字号体系**（`18px` / `14px` / `13px`，零 `< 13px` 字号），按行业注入差异化主题色（`--primary`），严禁 `transition: all`，必须声明 `@media (prefers-reduced-motion: reduce)` 与移动端 `390×844` 响应适配；切换/筛选使用 **Segmented Control 分段控件**；Drawer 内部严禁 `card-in-card` 套娃。
   - 采用 **「顶部单行 Masthead 导航 + 居中大留白工作区 (`1400px`) + Hairline 竖线分割无边框指标带 + 按需滑出抽屉 (Drawer)」** 的一线 SaaS 空间范式，彻底释放横向视野与呼吸感。
5. **🔗 真实业务数据联动与状态机闭环**：
   - 所有业务模块共享同一个内存状态树 (`STATE`) 与带版本自愈的 `localStorage` 持久化。
   - 搜索过滤、项目切换、字段映射确认、分案 A/B 模拟重算、合规人工复核、对账差异核销、指标口径切换及 CSV 导出必须 **100% 真实可用且跨模块实时联动**。

---

## ⚙️ 2. 标准作业链路 (Step-by-Step Workflow)

### Step 1: 深度阅读客户需求文档并提炼自然业务模块
1. 仔细阅读用户提供的需求说明书（PRD）、业务流程图或字段样本。
2. 将底层复杂工作流收敛提炼为 **5~7 个符合客户日常作业直觉的顶层业务模块**（将底层配置/规则自然融入「项目与规则配置」或对应业务视图中，绝不生搬硬套文档目录）。
3. 提取客户行业真实的**资方/项目名称、核心单据字段、状态流转枚举、业务计算公式（如不同项目的回款率口径、分案负荷上限）及典型异常场景**。

### Step 2: 合成高关联真实感业务数据 (`synthesize_demo_data.py`)
支持**直接解析需求文档 (`--prd`)** 或显式指定客户与行业模板（`collection-datacenter` / `ecommerce` / `cloud-finops` / `gaming` / `custom-prd`），生成 `demo_data.js` 与 `seed_data.json`：
```bash
python3 skills/client-demo-generator/scripts/synthesize_demo_data.py \
  --prd "<需求说明书.md路径>" \
  --rows 40 \
  --output-dir <目标输出目录>
```
（也可手动指定 `--client "<客户名称>" --industry <collection-datacenter|ecommerce|cloud-finops|gaming|custom-prd>`）
- **真联动与同源聚合**：所有报表、汇总 KPI 与图表均由明细层同源聚合计算，严禁静态割裂。
- **预埋真实业务异常**：在入库清洗（同名异义/格式冲突）、合规文本（疑似违规话术）、两侧对账（跨期入账/重复记账/退款未冲销）及尽调多候选碰撞中预埋真实待确认项，供现场点击处置。

### Step 3: 构建清爽浅色多模块 Web 演示系统 (`scaffold_web_demo.py`)
```bash
python3 skills/client-demo-generator/scripts/scaffold_web_demo.py \
  --prd "<需求说明书.md路径>" \
  --rows 40 \
  --output-dir <目标输出目录>
```
生成的 `<目标输出目录>` 仅保留干净纯粹的运行资产（支持 `file://` 离线双击打开）：
- `index.html`：零外部依赖的多模块 Web 业务系统（内置原生 SVG 图表、真分页、原件对照纠偏与动态 Schema 渲染）。
- `demo_data.js`：前端直接挂载的结构化业务数据载荷。
- `seed_data.json`：供接口或自动化校验探针读取的 JSON 数据源。

### Step 4: 执行代码纯净度与状态机真联动审计 (`audit_demo_quality.py`)
在交付给用户前，**必须运行自动化质量探针**：
```bash
python3 skills/client-demo-generator/scripts/audit_demo_quality.py <目标输出目录>
```
探针将严格执行以下检查（任何一项不通过即阻断交付）：
1. **零噪音门禁 (Zero-Noise Gate)**：扫描 `index.html` 与 `seed_data.json`，一旦发现 `WF01`、`WF02A`、`AC13`、`Q01`、`路演剧本`、`话术`、`商业代价转译` 等文档代号或自嗨词汇，立即报错拦截。
2. **语法与函数绑定门禁 (JS & Handler Gate)**：使用 `node --check` 校验内联 JS 语法零错误，并静态扫描所有 `onclick`/`onchange`/`oninput` 绑定的函数名，确保 100% 真实定义。
3. **Node.js 沙箱运行时真联动探针**：实际在 Node VM 沙箱中加载 `demo_data.js` 与前端逻辑，真实执行入库、合规、对账或通用单据核验操作，校验跨表状态联动、至少 2 个 SVG 图表渲染、主表列数 `<= 7` 及分页组件。
4. **CSS 动效与字号洁癖门禁**：校验 `<style>` 与内联样式中严禁出现 `transition: all` 或 `< 13px` 过小字号，且必须包含 `@media (prefers-reduced-motion: reduce)` 无障碍降级与行业主题色 CSS 变量。

### Step 5: 启动本地服务预览或容器部署 (`check_and_serve.sh`)
```bash
bash skills/client-demo-generator/scripts/check_and_serve.sh --serve <目标输出目录>
```

---

## 🚫 3. 边界与安全红线 (Limits & Security)
- **严禁硬编码个人本地路径**：所有脚本与文档一律使用相对路径或环境变量。
- **严禁提交真实客户隐私数据与密钥**：演示数据必须为脱敏合成数据（如债务人姓名 `张*强`、手机号 `138****5920`），严禁包含真实身份证号或 API 密钥。
