---
name: google-skills-lab-runner
description: 通过 CDP 接管已登录的 Edge 隐私窗口（默认 127.0.0.1:9222），用脚本工具包自动化完成 Google Skills for Partners（partner.skills.google）的课程与实操实验：启动/续做 Lab、驱动 Cloud Shell、点击 Check my progress 检查点、把 Lab 刷到 100 分、End Lab 五星评分、提交课程 Survey，并核验路径与课程是否全部 Completed。适用于“刷 Google Skills 课程和实验”“把 Lab 做到满分”“某个 checkpoint 不过”“课程显示未完成”等请求。课程流程决策可配合 google-partner-skills 使用。
version: 1.0.0
author: WorkBuddy
agent_created: true
---

# Google Skills 课程与实验自动化工具包

提供在**已登录的 Edge 浏览器**上，通过 CDP 自动化完成后台课程与实验的脚本工具与操作手册。课程/实验的**流程决策**参考 `google-partner-skills`；本 skill 负责**工程实现**：接管标签页、守护进程、Cloud Shell 输入、checkpoint 判定、收尾评分与核验。

只做平台正常操作：不伪造进度、不调隐藏评分接口、不改数据库。学生账号由 Lab 面板提供，自动登录。

## 前置条件

1. Edge 已用**合作伙伴账号**登录 `partner.skills.google`，并开启 CDP（启动含 `--remote-debugging-port=9222`）。
   ```bash
   curl -s http://127.0.0.1:9222/json/version
   ```
2. 本机有 Node（>=18）。脚本依赖 `playwright-core`；`scripts/_pw.js` 会自动探测常见位置（工作区 `.workbuddy/browser/node_modules`、skill 目录、`npm root -g`）。找不到时：
   ```bash
   cd <本 skill>/scripts && npm i playwright-core
   # 或 export PLAYWRIGHT_CORE_DIR=/path/to/node_modules
   ```
3. 在 `scripts/` 目录执行命令；截图落在 `./shots/`。`CDP_PORT` / `CDP_URL` 可覆盖 9222。

## 核心架构：守护进程 + HTTP 控制

**不要每次操作都新建 `connectOverCDP`**（并发易超时）。启动常驻守护进程持有页面，再用 `sd.js` 发指令：

| 守护进程 | 端口 | 用途 |
|---|---|---|
| `stu.js <email> <pass> <project>` | 9333 | 登录学生账号，持有 Cloud Shell/Console + 终端 |
| `uid.js` | 9336 | 学生 context 通用 UI 页（路径/课程/lab/Web Preview） |
| `auth.js` | 9337 | OAuth 同意/授权弹窗页 |

```bash
node stu.js <学生邮箱> <密码> <项目ID> 9333   # 后台运行（Bash run_in_background，勿用 &）
node uid.js 9336
node auth.js 9337
```
就绪标志：`DAEMON_READY` / `UID_READY` / `AUTH_READY`。发指令：
```bash
node sd.js '{"op":"eval","expr":"document.title"}' 9333
node sd.js '{"op":"goto","url":"https://..."}' 9336
node sdeval.js /tmp/expr.js 9336        # 复杂表达式写文件再 eval
```
`op`：`eval/goto/shot/click/clicktext/fill/type/press/clickxy/urls/text/newtab/tabs/wait/back/quit`。

## 标准流程

### 1. 看状态
```bash
node path_status.js <pathId>              # 每个活动 YES/no | href | prog
node course_status.js <courseTemplateId> <pathId>   # 课程内活动（含 LOCKED）
```
以 `ql-contents-menu` 的 `modules` JSON 中每个活动 `isComplete` 为准；`HEADER_COMPLETED` 仅参考。`Completion`/`Survey` 在 lab 未完成时是 `isLocked:true`，先做完 lab 才解锁。

### 2. 启 Lab + 登录学生账号
- 打开 `https://partner.skills.google/paths/<pathId>/course_templates/<courseId>/labs/<labId>` → 点 **Start**。
- 从右侧凭据面板读 `student-xx@qwiklabs.net` / 密码 / `projectId`（读 shadow DOM：递归 `e.shadowRoot`）。
- 起 `stu.js` 登录；遇 Welcome ToS 由脚本选国家/勾选/Agree 处理。

### 3. 驱动 Cloud Shell
```bash
node cmd.js /tmp/command.txt 5000 25     # 文件内容 → 终端回车 → 等 5s → 读末 25 行
```
- **先确认没断线**：页面文本含 `connection to your Google Cloud Shell was lost` 时点 `Reconnect`；其坐标会变，先用 `eval` 取实时 `getBoundingClientRect()` 再 `clickxy`，等 8s。
- 写大文件：`echo <base64> | base64 -d > file`；超长文本改用 xterm 粘贴事件一次性注入（见 playbook）。发完 `wc -l` + `grep` 校验。

### 4. 检查点
```bash
node lab_cp.js list <labId>          # i / vis / 坐标 / 当前 Score
node lab_cp.js click <i> <labId>     # 点第 i 个并轮询 Assessment Completed
```
索引是所有 `ql-button "Check my progress"` 的序号（含不可见）。失败显示 `Not quite`/`Try again`，按提示补齐该 Task **全部**动作（尤其 IAM 绑定/UI 确认）再点。

### 5. 收尾：End Lab + Survey
```bash
node lab_end.js <labId>              # End Lab → 五星 → 提交 → 处理 Are you sure
```
生效判据：URL 从 `course_sessions/...` 变为 `course_templates/...`（或课程菜单 lab=YES）。随后 `Completion` 自动 YES；`Survey` 单独提交：
```bash
# 打开 .../course_templates/<cid>/course_surveys/0 后
node survey.js
```

### 6. 核验
```bash
node path_status.js <pathId>        # 期望 COUNT N YES N HEADER_COMPLETED=true
```
再确认 `course_status.js` 里 `Completion`/`Survey`=YES。`Certifications 0` 属账号绑定（CM Connect），非课程内活动。

## 关键坑（详见 references/playbook.md）

- `labs/<id>` 页面丢失 → 重开 session URL；`course_sessions` 过期会 302 到 `course_templates`。
- 同一端口只能有一个守护进程；换学生账号先 `quit` 或换端口。
- 元素多在 **shadow DOM**，用递归 `e.shadowRoot`；Playwright locator 默认穿透开放 shadow root。
- 按钮被 overlay/snackbar 挡住 → 先 `Escape`/DOM `click()`，再不行用坐标。
- popup 小视口（500×600）里 `Allow`/`Confirm` 必须在页内 `scrollIntoView({block:'center'})` + DOM `click()`。
- 每个 lab 独立临时项目，OAuth/IAM/部署配置**不可跨 lab 沿用**。

## 参考文件
- `references/playbook.md` — 详细流程、DOM 结构速查（菜单/checkpoint/End Lab/Survey/OAuth）、4 类实验配方（Agent Identity、ADK+Gemini Enterprise、AI Applications、视频/Quiz 省时法）、症状→原因→解法对照表、脚本速查。
