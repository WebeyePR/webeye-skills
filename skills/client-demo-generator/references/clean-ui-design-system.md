#  🎨 企业级 Web 演示系统 UI/UX 设计与交互规范 (Enterprise Clean SaaS Design System)

本规范脱胎于 Google Cloud `ge-demo-generator` (`viewer.html` & `web-report`) 以及 Linear / Stripe / 飞书后台的现代生产力界面标准。所有通过 `client-demo-generator` 构建的客户演示系统，**必须严格遵循本规范**。

---

## 1. 四大核心戒律（Zero-Noise Guardrails）

1. **🚫 严禁暴露 PRD 内部编号与工程代号**
   - 导航栏、卡片标题、按钮、表头必须 100% 使用**客户日常办公的真实业务语言**（如：`多源资料入库`、`分池分案中心`、`每日对账与风险`、`经营报表与发布`、`历史留存与尽调`）。
   - **绝对禁止**在界面任何位置出现 `WF01`、`WF02A`、`AC13`、`Q01-Q06`、`Level 1/2/3` 等需求文档章节号或测试编号。
2. **🚫 严禁注入销售话术、路演提词器与浮夸标语**
   - 界面中**绝对禁止**出现“5·5·5 赢单路演剧本”、“商业代价转译”、“向甲方演示话术”、“四方协同架构脉冲”等销售自嗨模块。
   - 交付给客户的必须是一个**纯粹、专业、仿佛已经在线上稳定运行半年的真实企业级软件**。
3. **🚫 严禁使用压抑杂乱的暗黑赛博监控风**
   - 除非客户明确要求机房监控大屏，否则**一律采用明亮、清爽、高可读性的现代浅色生产力主题（Clean Light Mode）**。
4. **🚫 严禁单行挤压与重框堆砌**
   - 采用 **「顶部单行 Masthead 吸顶导航 + 居中大留白工作区 (`1400px`) + Hairline 竖线分割指标带」** 的现代一线 SaaS 布局，辅以按需滑出的详情抽屉（Drawer），消除传统侧边栏挤压与多盒子阴影堆砌感。

---

## 2. 色彩与排版系统 (Color & Typography Tokens)

在 `<style>` 根部统一声明并使用以下 CSS 变量：

```css
:root {
  /* 背景与表面层次 (Clean Apple/Linear Light Palette) */
  --bg: #F5F6F8;
  --surface: #FFFFFF;
  --surface-subtle: #F8FAFC;
  --surface-hover: #F1F5F9;
  
  /* 边框与分割线 */
  --border: #E2E8F0;
  --border-strong: #CBD5E1;
  
  /* 主品牌色 (按行业动态注入：金融深海靛 #1E40AF / 电商钴蓝 #4F46E5 / 云FinOps青蓝 #0284C7 / 游戏紫 #7C3AED) */
  --primary: #1E40AF;
  --primary-hover: #1E3A8A;
  --primary-light: #EFF6FF;
  
  /* 语义状态色 (严格按业务含义着色) */
  --success: #16A34A;
  --success-bg: #DCFCE7;
  --warning: #D97706;
  --warning-bg: #FEF3C7;
  --danger: #DC2626;
  --danger-bg: #FEE2E2;
  --info: #0284C7;
  --info-bg: #E0F2FE;
  
  /* 文本层级与三字号克制排版 (3-Size Body Discipline, >= 13px) */
  --text-main: #0F172A;      /* 主标题、核心数值 */
  --text-secondary: #475569; /* 正文、表格内容 */
  --text-muted: #64748B;     /* 辅助说明、表头标签 */
  --text-heading: 18px;
  --text-body: 14px;
  --text-sm: 13px;
  
  /* 圆角与阴影 */
  --radius-lg: 12px;
  --radius-md: 10px;
  --radius-sm: 6px;
  --shadow-xs: 0 1px 2px rgba(15, 23, 42, 0.04);
  --shadow-sm: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
  --shadow-lg: 0 10px 25px -5px rgba(15, 23, 42, 0.12), 0 8px 10px -6px rgba(15, 23, 42, 0.08);
}
```

- **字体与动效洁癖规范**：
  - 正文使用 `'Inter', -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif`；金额、批次号、案件编号、时间等数字列必须添加 `font-variant-numeric: tabular-nums;` 确保上下严格对齐。
  - 严禁使用 `transition: all`，必须显式声明过渡属性（如 `transition: background-color 0.15s ease, border-color 0.15s ease;`），并始终附带 `@media (prefers-reduced-motion: reduce)` 无障碍降级。
  - **图多字少与零容器堆砌**：严禁使用顶部说明条（`.context-strip`）与长句副标题（`.card-subtitle`）；每个业务视图必须配置 **2+ 个原生零依赖 SVG 可视化图表**（Donut / Horizontal Bar / Funnel / Sparkline），支持点击图表扇区或柱条直接过滤列表；Drawer 抽屉内部使用扁平分割 `.drawer-section`，严禁 `card-in-card` 嵌套；主表格严格控制在 **5–7 列单行截断**。

---

## 3. 页面骨架与交互纵深标准

### 3.1 顶部全局上下文栏 (Top Context Bar) 与左下角账号弹窗 (Account Popover)
- 左侧导航栏底部：放置真实 SaaS **账号头像触发器 + 上拉弹窗 (`.account-popover`)**，用于切换当前登录岗位权限与恢复初始业务数据，避免在顶栏暴露“演示角色切换/重置演示数据”等违和控件。
- 顶栏右侧：
  - **当前资方/项目选择器**（如：`全部获准项目` / `江苏银行·个贷M3专案` / `海尔消费金融·委外批次` / `平安普惠·车贷专项`），切换项目时全站数据、指标口径与规则包联动过滤。
  - **导出当前报表 (`CSV`)** 按钮（仅单行短标签，禁止折行）。
- 状态筛选与口径切换：优先使用 **Segmented Control 分段控件**（`.segmented` / `.segmented-btn`），禁止堆砌长排实心按钮墙。

### 3.2 核心业务模块视图 (4~6 个高内聚业务模块)
每个业务模块内部保持清爽的三段式呼吸感：
1. **顶部核心指标条 (KPI Strip, 4 卡片)**：展示当前模块最关键的 4 个真实业务计数/金额（由底层 `STATE` 实时聚合计算，点击卡片可快速过滤下方列表）。
2. **中段业务操作台 / 交互工具栏**：
   - 搜索框、状态筛选胶囊（Filter Chips）、核心业务动作按钮（如 `新建批次导入`、`A/B 策略重算预演`、`发起两侧自动核差`、`切换项目核算口径`）。
3. **主业务数据表 / 对照工作区**：
   - 清晰的表头、合理的列宽、状态徽章（Badge）、行尾真实操作按钮（如 `查看原件与映射`、`人工复核`、`核销差异`、`生成尽调报告`）。
   - 点击任意行或操作按钮，滑出右侧 **详情抽屉 (Slide-over Drawer)**，展示完整的单据对照（如：甲方原始附件 vs 系统清洗后字段、内部台账 vs 资方回款单、通话转写原文高亮 vs 合规规则条款），并提供可真实提交的处置表单。
