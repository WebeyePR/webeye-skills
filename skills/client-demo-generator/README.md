# 🚀 客户高保真业务系统 Demo 生成引擎 (`client-demo-generator` v3.0)

面向客户方案演示与 PoC 验收场景，深度解析客户需求文档（PRD、业务流程图、数据字典），自动生成一套**清爽现代浅色 SaaS 界面、零废话噪音、搭载真实感业务数据且全流程可真实操作**的纯 Web 业务系统。

---

## ✨ 核心特性 (Why v3.0)

1. **纯净真实的软件体验（Zero-Noise）**：
   - 彻底摒弃“销售话术提词器”、“PRD 章节代号（`WF01`/`AC13`/`Q01`）”、“浮夸标语”等非业务噪音。
   - 采用对标 Google Cloud `ge-demo-generator` (`viewer.html`) 与 Linear / 飞书后台的 **Clean Light SaaS 浅色生产力风格**（`#F5F6F8` 底色 + `#FFFFFF` 纯白卡片 + `#4F46E5` 靛蓝主色）。
2. **完整的业务模块与真实交互**：
   - 支持按项目/资方隔离过滤、多渠道原件入库与字段清洗映射、准入检查与 A/B 分案预演、作业文本合规复核、指标口径计算与报表发布、两侧对账核差与风险跟进、历史版本同比与尽调报告生成、项目字段与规则版本配置。
   - 内置右侧滑出式单据详情抽屉（Slide-over Drawer）、角色权限守卫、真实 `Blob` CSV 导出与带 Schema 版本自愈的 `localStorage` 状态机。
3. **高关联预埋业务数据**：
   - 自动合成具备 100% 主外键血缘关联的业务数据，并预埋 10%~15% 的字段冲突、合规疑点与跨期对账差异，确保每一次点击筛选、复核、重算与导出都真实可信。

---

## 🛠️ 快速使用

### 1. 一键生成客户业务系统 Demo
```bash
python3 skills/client-demo-generator/scripts/scaffold_web_demo.py \
  --client "测试企业" \
  --industry collection-datacenter \
  --rows 40 \
  --output-dir tmp/demo-datacenter-trial
```

### 2. 运行代码纯净度与功能质量探针
```bash
python3 skills/client-demo-generator/scripts/audit_demo_quality.py tmp/demo-datacenter-trial
```

### 3. 本地秒级启动服务
```bash
bash skills/client-demo-generator/scripts/check_and_serve.sh --serve tmp/demo-datacenter-trial
```

### 4. 运行单元测试
```bash
python3 -m unittest discover -s skills/client-demo-generator/tests -v
```
