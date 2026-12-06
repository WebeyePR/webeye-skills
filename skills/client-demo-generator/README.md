# 🚀 客户高保真业务系统 Demo 生成引擎 (`client-demo-generator` v6.0)

面向客户方案演示与 PoC 验收场景，深度解析客户需求文档（PRD、业务流程图、样本表），自动生成一套**一线现代浅色 SaaS 界面、零废话噪音、搭载真实感业务数据且全流程可真实操作**的纯 Web 业务系统（支持 `file://` 离线双击直接运行）。

---

## ✨ 核心特性 (Why v6.0)

1. **一线 SaaS 视觉与空间秩序**：
   - 采用 **「顶部单行 Masthead 导航 + `1400px` 居中高留白工作区 + Hairline 竖线指标带 + `1.42fr : 1fr` 非对称 Bento 布局」**，配备双层轻弥散阴影与品牌色竖条标题锚点。
   - 内置 **15px–16px 线性 SVG 图标库**（零系统 Emoji 混杂），并根据行业自动注入专属主题色（金融深海靛 `#1E40AF` / 电商钴蓝 `#4F46E5` / 云 FinOps 青蓝 `#0284C7` / 游戏紫 `#7C3AED` / 定制 `#0F766E`）。
2. **高质感原生 SVG 可视化与微交互**：
   - 折线图与 KPI Sparkline 采用 **30%→0% 透明渐变面积填充**，柱状图采用顶部圆角微渐变，全面动态跟随主题色。
   - 悬停图表 **0ms 即时弹出毛玻璃 Floating Tooltip**；支持 **`⌘K / Ctrl+K` 全局命令面板**（快速切换模块/专案/角色或直达任意单据详情）与 **`Esc` 逐层关闭浮层**。
3. **纯净真实的业务状态机与 12 项自动门禁**：
   - 彻底屏蔽 `WF01`/`AC13` 等 PRD 内部代号与销售路演话术；支持整行点击进入滑出式详情抽屉（Drawer）、角色权限守卫、防抖与中文 IME 搜索、空状态一键重置、真实 `Blob` CSV 导出与版本自愈 `localStorage`。
   - 内置 `audit_demo_quality.py` **12 项质量与纯净度门禁**（含 Node.js VM 运行时真联动探针、`<13px` 字号与 `transition: all` 拦截、JS 重复函数与硬编码颜色检查）。

---

## 🛠️ 快速使用

### 1. 一键解析 PRD 或指定行业生成 Web Demo
```bash
# 方式 A：直接解析客户 PRD 文档自动提取业务模块与专案
python3 skills/client-demo-generator/scripts/scaffold_web_demo.py \
  --prd "<需求说明书.md路径>" \
  --rows 40 \
  --output-dir tmp/demo-datacenter-trial

# 方式 B：显式指定客户名称与行业模板 (collection-datacenter / ecommerce / cloud-finops / gaming / custom-prd)
python3 skills/client-demo-generator/scripts/scaffold_web_demo.py \
  --client "某云原生企业" \
  --industry cloud-finops \
  --rows 26 \
  --output-dir tmp/demo-finops-trial
```

### 2. 运行 12 项代码纯净度与状态机质量审计
```bash
python3 skills/client-demo-generator/scripts/audit_demo_quality.py tmp/demo-datacenter-trial
```

### 3. 本地秒级启动 HTTP 预览服务
```bash
bash skills/client-demo-generator/scripts/check_and_serve.sh --serve tmp/demo-datacenter-trial
```

### 4. 运行技能自动化单元测试
```bash
python3 -m unittest discover -s skills/client-demo-generator/tests -v
```
