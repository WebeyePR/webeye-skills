# Webeye AI 技能清单

本文档是 Webeye CSBU 部门 AI 技能的索引。它不仅涵盖了目前已上线的生产级技能，还包含精选的第三方资源，并对其进行初步评估，为未来的技能规划、开发和复用提供参考。

---

## 内部技能 (Webeye 自研)

| 技能名称 | 状态 | 工程化复杂度 | 可复用性 | 核心作用 |
| :--- | :--- | :--- | :--- | :--- |
| [**example-skill** (示例技能)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/example-skill) | ✅ 生产可用 | 低 | 高 | 技能示例，演示技能标准结构与基础文本摘要功能。 |
| [**feishu-crm-copilot** (飞书 CRM 提效助手)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/feishu-crm-copilot) | ✅ 生产可用 | 中 | 中 | 将销售沟通原始素材（文字/截图/会议记录等）转化为 CRM 结构化数据自动提交。 |
| [**feishu-knowledge-base** (指定飞书知识库)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/feishu-knowledge-base) | ✅ 生产可用 | 中 | 高 | 基于飞书知识库的检索增强生成 (RAG) 问答。 |
| [**feishu-dynamic-task-feedback** (飞书消息进度条)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/feishu-dynamic-task-feedback) | 🚧 调试中 | 低 | 高 | 通过动态表情提供实时视觉进度反馈。 |
| [**google-partner-skills** (Google Skills for Partners 课程助手)](./skills/google-partner-skills) | ✅ 生产可用 | 中 | 高 | 在内置浏览器中续做 partner.skills.google 课程和测验，自动登录临时学生账号，完成实操实验并逐项核对评分。 |
| [**gcp-support-ticket** (GCP 工单助手)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/gcp-support-ticket) | ✅ 生产可用 | 低 | 中 | 协助起草并优化符合 GCP 最佳实践的技术支持工单。 |
| [**feishu-contract-audit** (飞书合同审核)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/feishu-contract-audit) | ✅ 生产可用 | 中 | 低 | 自动解析 GCP 合同条款并录入飞书 Checklist。 |
| [**content-broadcast** (内容分发助手)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/content-broadcast) | ✅ 生产可用 | 中 | 中 | 内容多渠道解析与自动化定向广播分发。 |
| [**billing-config-error** (账单纠错工具)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/billing-config-error) | ✅ 生产可用 | 中 | 低 | 账单系统重复配置纠错与故障链路追踪。 |
| [**agent-proxy-communication** (代理通信协议)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/agent-proxy-communication) | 🚧 调试中 | 中 | 高 | 解决跨 Agent 协作时的身份识别问题。 |
| [**feishu-crm-automation** (飞书自动化提交工单)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/feishu-crm-automation) | 🚧 开发中 | 高 | 低 | 自动化执行飞书 aPaaS 工单的静默创建与状态轮询。 |
| [**ai-daily-digest** (AI 每日资讯)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/ai-daily-digest) | ✅ 生产可用 | 低 | 高 | 统一采集 AI 新闻简报与产品发布，跨源去重排序，生成含趋势分析的每日报告。 |
| [**wechat-daily-monitor** (微信公众号监控)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/wechat-daily-monitor) | ✅ 生产可用 | 中 | 高 | 基于公众号名称列表的每日发文监控与历史文章获取，生成每日摘要简报。 |
| [**crm-followup-writer** (业务一部CRM跟进自动同步)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/crm-followup-writer) | ✅ 生产可用 | 中 | 高 | 将口述或粘贴的客户跟进进展，自动解析并写入业务一部共享 CRM 客户跟进记录表。 |
| [**webeye-kb-organizer** (WebEye 知识库文档整理器)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/webeye-kb-organizer) | ✅ 生产可用 | 低 | 高 | 自动将零散文档/飞书链接/纪要整理为标准格式，并一键归类入库到部门飞书「WebEye 云服务知识库」对应目录。 |
| [**change-watch** (变更雷达)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/change-watch) | ✅ 生产可用 | 中 | 高 | 监控指定目标（公司/产品线/模型）的变更并沉淀为可查询的变更流水。 |
| [**market-intel** (市场情报雷达)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/market-intel) | 🚧 开发中 | 高 | 高 | 监控 AI/电商/游戏行业动态并发现潜在客户：融资/招聘等事实聚合企业档案，多条件规则匹配打分，飞书简报与线索推送。 |
| [**client-demo-generator** (客户业务系统 Demo 生成器)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/client-demo-generator) | ✅ 生产可用 | 高 | 高 | 面向客户方案演示与 PoC 验收交付场景，深度解析客户需求文档（PRD/业务流程图/样本表），自动构建清爽现代浅色 SaaS 风格、零废话噪音、含高关联真实业务数据与完整闭环交互的纯 Web 业务系统 Demo。 |
| [**google-course-automator** (Google Skills 课程自动化助手)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/google-course-automator) | ✅ 生产可用 | 中 | 高 | 接管已登录浏览器自动推进 Google Skills（`skills.google`）课程与 Skillshop 考试：视频标记完成、Quiz 读题作答与重考、Lab/文档跳过、进度读取及 GEAR 权益/点数只读诊断。 |
| [**google-skills-lab-runner** (Google Skills 课程与实验自动化工具包)](https://github.com/WebeyePR/webeye-skills/tree/main/skills/google-skills-lab-runner) | ✅ 生产可用 | 中 | 高 | 通过 CDP 接管已登录 Edge 浏览器，自动化完成 `partner.skills.google` 课程与实操 Lab：启动/续做实验、驱动 Cloud Shell、点击 Check my progress 刷到满分、End Lab 五星评分、提交 Survey 及核验完成状态。 |

## 外部常用技能 (第三方)

| 技能名称 | 状态 | 工程化复杂度 | 可复用性 | 核心作用 |
| :--- | :--- | :--- | :--- | :--- |
| [**security-audit** (安全审计)](https://clawhub.ai/skills?q=security-audit) | ✅ 生产可用 | 中 | 高 | **必装**：新加技能后的安全扫描，防止权限越界。 |
| [**skill-creator** (技能创建者)](https://clawhub.ai/skills?q=skill-creator) | ✅ 生产可用 | 中 | 高 | **必装**：一键生成符合本项目规范的技能脚手架。 |
| [**proactive-agent** (主动代理)](https://clawhub.ai/skills?q=proactive-agent) | ✅ 生产可用 | 高 | 中 | 让 Agent 具备预判需求并主动规划多步任务的能力。 |
| [**baoyu-slide-deck** (幻灯片库)](https://clawhub.ai/skills?q=baoyu-slide-deck) | ✅ 生产可用 | 中 | 中 | 根据大纲自动生成系列 PPT 幻灯片预览图。 |
| [**baoyu-image-gen** (绘图专家)](https://clawhub.ai/skills?q=baoyu-image-gen) | ✅ 生产可用 | 中 | 中 | 集成 DALL-E 3、Imagen 等多引擎的高性能绘图工具。 |
| [**ga4-analytics** (流量分析)](https://clawhub.ai/skills?q=ga4-analytics) | ✅ 生产可用 | 中 | 中 | 深度链接 GA4 与搜索中心，提供自动化流量洞察。 |
| [**google-trends** (趋势监控)](https://clawhub.ai/skills?q=google-trends) | ✅ 生产可用 | 中 | 中 | 自动监控热门关键词及热度对比。 |
| [**text-to-pdf** (格式转换)](https://clawhub.ai/skills?q=text-to-pdf) | ✅ 生产可用 | 低 | 高 | 支持文本与素材快速转成标准的 PDF 文档。 |
| [**reddit-insights** (情感挖掘)](https://clawhub.ai/skills?q=reddit-insights) | ✅ 生产可用 | 中 | 中 | 基于语义搜索对 Reddit 社区进行痛点与趋势分析。 |

---

## 评估标准

我们从三个维度对每项技能进行工程化评估：

- **状态**: 
    - ✅ **生产可用**: 已通过测试，稳定运行。
    - 🚧 **开发中 / 调试中**: 逻辑待完善或正在对接 API。
- **工程化复杂度**: 
    - **高**: 需要复杂的 Infra 依赖（如向量库）或重型业务编排。
    - **中**: 需要标准 API 对接与中等规模的数据处理。
    - **低**: 基于 Prompt 或轻量级脚本，开箱即用。
- **可复用性**: 
    - **高**: 通用模式，与特定业务解耦。
    - **中**: 平台绑定（如飞书）但逻辑可平移。
    - **低**: 为特定业务场景高度定制。

---
*注：本文件由维护者手动更新，用于全景能力展示。更多技术细节请参考 [README.md](https://github.com/WebeyePR/webeye-skills/tree/main/README.md)*
