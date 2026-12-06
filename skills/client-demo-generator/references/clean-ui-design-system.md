# 🎨 企业级 Web 演示系统 UI/UX 设计与交互规范 (Enterprise Clean SaaS Design System v6.0)

本规范融合 Google Cloud `ge-demo-generator`、`gemini-frontend-design` 以及 Linear / Stripe / Vercel / `miniso_mvp-new` 的现代生产力界面标准。所有通过 `client-demo-generator` 构建的客户系统，**必须严格遵循本规范**。

---

## 1. 四大核心戒律（Zero-Noise Guardrails）

1. **🚫 严禁暴露 PRD 内部编号与工程代号**
   - 导航栏、卡片标题、按钮、表头必须 100% 使用**客户日常办公的真实业务语言**（如：`工作台`、`资料入库`、`分案与合规`、`对账与风险`、`经营报表`、`历史尽调`）。
   - **绝对禁止**出现 `WF01`、`WF02A`、`AC13`、`Q01-Q06`、`Level 1/2/3` 等内部代号。
2. **🚫 严禁注入销售话术、路演提词器与系统 Emoji**
   - 界面中**绝对禁止**出现“5·5·5 赢单路演剧本”、“商业代价转译”、“数据实时联动已开启”、“重置演示数据”等暴露演戏感的文案。
   - **禁止在导航、二级页签与按钮中混用原生系统 Emoji**（统一使用内置 `15px–16px` 线性 SVG 矢量图标）。
3. **🚫 严禁单调重框堆砌与暗黑监控大屏风**
   - 默认采用明亮高可读的浅色生产力主题（Clean Light Mode）。
   - 采用 **「顶部单行 Masthead 吸顶导航 + 居中大留白工作区 (`1400px`) + Hairline 竖线分割指标带 + `1.42fr : 1fr` 非对称 Bento 布局」**，消除传统侧栏挤压与盒套盒压迫感。
4. **🚫 严禁静态占位图表与粗糙提示**
   - 必须使用原生零依赖 SVG 可视化（含 `<linearGradient>` 渐变面积填充、圆角渐变柱图），并挂载 **0ms 响应的毛玻璃 Floating Tooltip**（`#chartTooltip`）取代延迟 1s 的原生 `<title>`。

---

## 2. 色彩、光影与排版令牌 (Color, Shadow & Typography Tokens)

```css
:root {
  /* 背景与表面层次 */
  --bg: #F5F6F8;
  --surface: #FFFFFF;
  --surface-subtle: #F8FAFC;
  --surface-hover: #F1F5F9;

  /* 边框与分割线 */
  --border: #E2E8F0;
  --border-strong: #CBD5E1;

  /* 文本层级（全站满足 WCAG AA 4.5:1 对比度） */
  --text-main: #0F172A;      /* 主标题、核心数值 */
  --text-secondary: #475569; /* 正文、表格内容 */
  --text-muted: #526075;     /* 辅助说明、表头标签 */

  /* 行业动态主题主色（严禁图表硬编码 #4F46E5） */
  --primary: #2563EB;        /* 金融柔雾钴蓝 #2563EB / 电商 #4F46E5 / 云FinOps #0284C7 / 游戏 #7C3AED / 定制 #0F766E */
  --primary-hover: #1D4ED8;
  --primary-light: #EFF6FF;

  /* 语义状态色（深色阶确保徽章文字高对比度） */
  --success: #15803D;
  --success-bg: #DCFCE7;
  --warning: #B45309;
  --warning-bg: #FEF3C7;
  --danger: #B91C1C;
  --danger-bg: #FEE2E2;
  --info: #0369A1;
  --info-bg: #E0F2FE;

  /* 三字号正文体系 (>= 13px) 与展示阶梯 */
  --text-heading: 18px;      /* 卡片标题 */
  --text-body: 14px;         /* 正文、导航、表格 */
  --text-sm: 13px;           /* 辅助标签、按钮、徽章（禁止 <13px） */

  /* 圆角与双层轻弥散阴影 */
  --radius-lg: 12px;
  --radius-md: 10px;
  --radius-sm: 6px;
  --shadow-xs: 0 1px 2px rgba(15, 23, 42, 0.04);
  --shadow-sm: 0 6px 22px -8px rgba(15, 23, 42, 0.08), 0 2px 6px -2px rgba(15, 23, 42, 0.04);
  --shadow-lg: 0 14px 32px -6px rgba(15, 23, 42, 0.14), 0 6px 12px -4px rgba(15, 23, 42, 0.06);
}
```

- **排版与锚点规范**：
  - 数字列统一 `font-variant-numeric: tabular-nums;`，页面主标题 `20px`、KPI 核心数字 `26px`（`letter-spacing: -0.03em`）。
  - 所有 `.card-title` 配置 `3.5px × 15px` 品牌色竖条锚点（`::before`），提升快速扫描效率。
- **动效与无障碍规范**：
  - 严禁 `transition: all`，仅显式声明过渡属性；始终提供 `:focus-visible` 键盘轮廓与 `@media (prefers-reduced-motion: reduce)` 降级。

---

## 3. 页面骨架与交互纵深标准

### 3.1 顶部单行 Masthead 与右上角账号弹窗
- **Masthead (`min-height: 60px`, 半透明吸顶)**：
  - 左侧：渐变光泽品牌图标 + 系统主标题。
  - 中部：4~6 个单行业务模块 Tab（含线性 SVG 图标与真实待办数字计数）。
  - 右侧：用户头像触发器 + 下拉弹出菜单（`.account-popover`），收拢岗位角色切换与“恢复初始数据快照”。
- **工作区上下文操作行**：左侧 `<h1>` 当前模块标题 + 项目筛选器 + 防抖搜索框（含中文输入法 `composition` 守卫与 `✕` 清空按钮）；右侧 `⌘K 快捷跳转` 入口与 `导出明细 CSV` 按钮。

### 3.2 模块内部视觉节奏与交互闭环
1. **业务全景流水线视觉舞台 (`.visual-stage`)**：以点阵底纹 + 虚线飞线锚点串联 4~5 个悬空毛玻璃环节卡片，仅对存在待处理/阻断瓶颈的节点亮起焦点圆点，点击直达对应模块。
2. **Hairline 竖线分割指标带 (`.kpi-grid`)**：一体式圆角白底容器内以 `1px` 竖线分割 4 项北极星指标（90% 中性墨黑/冷灰，仅核心回款保留主色强调），附带渐变面积 Sparkline。
3. **非对称 Bento 可视化舞台 (`.chart-grid-bento`, `1.42fr : 1fr`)**：柔雾透明度渐变柱图与 `16px` 轻量单色阶环形图并排，支持点击图元过滤列表与 0ms Floating Tooltip。
4. **5–7 列单行主表 + 整行点击 + 抽屉 (`Drawer`)**：
   - 状态筛选优先采用 **Segmented Control 分段控件**（`.segmented`）。
   - 主表所有业务行支持整行点击滑出右侧 `Drawer`（内部扁平 `.drawer-section`，零 `card-in-card` 嵌套）；筛选为空时展示 `empty-state` 与一键重置按钮。
   - 支持全局 **`⌘K / Ctrl+K` 命令面板** 与 **`Escape` 逐层关闭浮层**。

### 3.3 移动端 `390×844` 响应式底线
- Masthead 在窄屏下自动将横向 Tab 折为第二行可滑动条（`flex: 0 0 100%`），上下文控件与 `.kpi-grid` 自动转单列，确保零横向溢出。
