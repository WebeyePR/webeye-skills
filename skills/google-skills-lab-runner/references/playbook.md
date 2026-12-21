# Google Skills 实验自动化 Playbook（踩坑与配方）

本文档记录在 `partner.skills.google` 上通过 CDP 自动化完成课程与实操实验时，经过验证的工程细节、DOM 结构与排错对照。**不包含任何账号密码、令牌或密钥**，这些一律从 Lab 面板实时读取。

---

## 1. 环境与架构

### 1.1 CDP 接管
- 用户的 Edge 隐私窗口已登录合作伙伴账号，启动参数含 `--remote-debugging-port=9222`。
- 连接：`chromium.connectOverCDP('http://127.0.0.1:9222')`。
- 默认 context 里是**合作伙伴账号**（partner.skills.google）；用 `b.newContext()` 新建的隔离 context 用于**学生账号**（qwiklabs 临时账号）。
- 健康检查：
  ```bash
  curl -s http://127.0.0.1:9222/json/version   # Browser / webSocketDebuggerUrl
  curl -s http://127.0.0.1:9222/json/list      # 页面列表（title | url）
  ```

### 1.2 守护进程模型（关键）
反复 `connectOverCDP` 在并发/多次调用时容易超时（30s/60s 超时），且 `newContext()` 建的页面在进程退出后可能消失。稳妥做法是**每个角色起一个常驻守护进程**，持有 page，再用 HTTP 发操作指令：

| 守护进程 | 端口 | 持有内容 |
|---|---|---|
| `stu.js <email> <pass> <project>` | 9333 | 学生账号 context + Cloud Shell/Console 页面 |
| `uid.js` | 9336 | 学生 context 里的通用 UI 页面（路径/课程/lab/Web Preview） |
| `auth.js` | 9337 | OAuth 同意/授权弹窗页 |

启动方式：**后台任务**（Bash 工具的 `run_in_background: true`），不要用 shell `&`。
启动成功的标志：终端打印 `DAEMON_READY` / `UID_READY` / `AUTH_READY`。

发指令：
```bash
node sd.js '{"op":"eval","expr":"document.title"}' 9333
node sd.js '{"op":"goto","url":"https://..."}' 9336
node sdeval.js /tmp/expr.js 9336     # 复杂/长表达式写成文件
```

统一 `op`：`eval` `goto` `shot` `click` `clicktext` `fill` `type` `press` `clickxy` `urls` `text` `newtab` `tabs` `wait` `back` `quit`。

> 端口冲突：同一端口只能有一个守护进程。切换学生账号前先 `sd.js '{"op":"quit"}' <port>` 或换端口。

### 1.3 账本（建议每轮简记）
`课程/活动/状态/lab 分数/剩余时间/缺分项/下一步`。断线、重开、用户手动操作后以**页面最新状态**为准，避免重复提交/重复部署。

---

## 2. 关键 DOM 结构速查

### 2.1 路径/课程菜单 `ql-contents-menu`
`document.querySelector('ql-contents-menu').getAttribute('modules')` 是一段 JSON，递归遍历找活动节点：
```js
{ title, href, id, isComplete, progress, isLocked, disabled }
```
- 完成判定以 `isComplete` 为准；`HEADER_COMPLETED` 只是参考（有时 true/false 与活动实际不符）。
- `Completion` / `Survey` 在 lab 未完成时：`isLocked:true, disabled:true`，菜单里是 `activity-no-link` + 锁图标。lab 一完成它们会自动解锁/变 YES。
- `href` 里 `course_sessions/<id>/labs/<labId>` 表示正在计时的 lab 会话；结束后变成 `course_templates/<courseId>/labs/<labId>`。

### 2.2 Lab 检查点 `Check my progress`
- 按钮是 `ql-button`，文本 `Check my progress`。
- Playwright locator 默认穿透 **开放 shadow DOM**：`p.locator('ql-button').filter({ hasText: /Check my progress/i })` 能拿到全部（含不可见的）。
- **索引是「所有匹配」的序号**，不是只数可见的。先用 `lab_cp.js list` 看 `i` 和 `vis`，再 `click <i>`。
- 点击后页面会显示 `Assessment Completed!`（通过）或 `Not quite` / `Try again`（未通过），并更新 `Score: NN / 100`、`NNm left`。
- 判定通常校验「该 Task 的**全部**要求」，少做一步（尤其 IAM 绑定 / 某个 UI 确认）就会失败。失败时回到页面提示文字逐项补齐再点。

### 2.3 End Lab 评分对话框
- 触发：递归 shadow DOM 找 `MD-TEXT-BUTTON` / `QL-BUTTON`，`textContent` 精确匹配 `End Lab`（`^End Lab$`），`e.click()`。
- 评分控件：`#lab-review-rateit .rateit-range`，点**右端**（`x + width - 6`）设为 5 星，读 `#lab-review-rateit` 的 `aria-valuenow`（应为 `5`）。
- 提交按钮：`ql-button#submit`，用 `getBoundingClientRect()` 中心坐标真实点击（直接 shadow DOM `button.click()` 常失败）。
- 提交后弹确认框：`ql-dialog#js-lab-are-you-sure-dialog`，其 shadow root 里是 `<dialog>`；确认按钮可能是 `ql-button#js-are-you-sure-button`。**该按钮的 bounding rect 可能在视口外/宽度为 0**，鼠标点不到 → 用 DOM `btn.click()` 兜底。
- 结束生效的判据：URL 从 `course_sessions/...` 变成 `course_templates/...`（或课程菜单里 lab 变 YES）。即使确认框看似没关，检查菜单即可确认。

### 2.4 课程 Survey
- 页面 URL 含 `course_surveys`（如 `/course_templates/<id>/course_surveys/0`）。
- 单选是普通 `input[type=radio]`（可能在 shadow DOM）。按 `name` 分组，每组选「正面」项：选项 ≥5 时取倒数第 2 个，否则取最后一个。
- 提交按钮：递归找 `button / ql-button / input[type=submit] / [role=button]`，`textContent`/`value`/`label` 匹配 `Submit`（或 `提交`）。
- 成功标志：页面出现 `Completed: <时间>`。

### 2.5 OAuth 同意页（3LO / Agent Auth）
- 授权页 URL 常是 `.../oauth/authorize?...` 或 `accounts.google.com/...`。
- 点 `Authorize` / `Allow` / `Approve`：先用 `scrollIntoView({block:'center'})` 再 DOM `click()`。
- 某些 Gemini Enterprise 的 `Allow` / `Confirm Workforce Identity` 按钮在 **500×600 popup 视口之外**且 class 含 `mat-mdc-button-disabled-interactive` → 必须 scrollIntoView + DOM click（真实坐标点不到）。

---

## 3. 标准流程

### Step 0 · 前置
```bash
node path_status.js <pathId>       # 看 14 个活动谁还没 YES
```
找出 `no` 的活动；若是 `course_templates/<cid>`，再：
```bash
node course_status.js <courseTemplateId> <pathId>
```
看课程内哪个 lab / Completion / Survey 未完成。

### Step 1 · 启动 Lab 并登录学生账号
1. 浏览器打开 `https://partner.skills.google/paths/<pathId>/course_templates/<courseId>/labs/<labId>`，点 **Start**。（可能遇到 reCAPTCHA 图片验证——按网格坐标点选，或用 `cap*.js` 类脚本看截图选。）
2. 从 lab 右侧凭据面板读取 `student-xx@qwiklabs.net` / 密码 / `projectId` / 区域 / Portal URL。读侧边 sheet 要递归 shadow DOM。
3. 用凭据起 `stu.js`：
   ```bash
   node stu.js <email> <pass> <projectId> 9333
   ```
   若出现 Welcome ToS：选国家（United States）、勾 checkbox、点 Agree and continue（脚本已内置处理）。
4. `uid.js` 负责 UI 页面：打开 Web Preview / console 页面时，若跳账号选择，点「使用其他账号」输入学生账号。

### Step 2 · 读 lab 指令（命令模板）
lab 手册里的命令通常需要**替换占位符**（`<PROJECT_ID>`、区域、门户 URL、`<WEB_HOST>` 等）。把手册里出现的替换值统一 `sed` 生成一份本地命令清单再执行。
常用替换点：
- 项目 ID / 项目号（`gcloud projects describe <proj> --format="value(projectNumber)"`）
- region（如 `us-east1` → `us-east4`，要和实际一致）
- 门户 URL（lab 凭据面板里的 `*.run.app`）
- `DEV_URL`：`export DEV_URL="https://8501-${WEB_HOST}"`，`WEB_HOST` 在 Cloud Shell 里可读。

### Step 3 · 驱动 Cloud Shell
```bash
node cmd.js /tmp/cmd.txt 5000 25
```
- 原理：`op:click textarea.xterm-helper-textarea` → `op:type` 文本 → `op:press Enter` → 读 `.xterm-rows > div` 末 N 行。
- **断线检测与恢复**（最常见阻塞）：
  ```js
  // 页面文本含 "connection to your Google Cloud Shell was lost"
  true
  ```
  用 `sd.js eval` 查 `Reconnect` 按钮的 `getBoundingClientRect()` 实时坐标，再 `clickxy`。**坐标会变**（见过 y=647 → 671），不要写死。点完等 8–9 秒再读。
- 长文件写入：
  - 中小文件：`echo <base64> | base64 -d > path`（把 base64 写进 `/tmp/c.txt` 用 `cmd.js` 发）。注意不要把上一条输出残留拼进命令，容易 `base64: invalid input`；分两条发、中间 sleep，发完 `wc -l` 校验。
  - 超长文本（如 14KB 的 `main.py`）：逐字符输入太慢，改用 xterm 粘贴事件一次性注入：
    ```js
    // atob(base64) -> insertText into textarea (dispatch paste)
    ```
    注入后再 `press Enter`，然后 `wc -l` + `grep` 关键行校验。
- 耗时命令（deploy、uv lock、克隆仓库）会超过 `cmd.js` 的等待：先用较小 wait 发出去，之后另起 `eval` 轮询终端尾部；若中断，先 Reconnect 再看日志是否已完成。

### Step 4 · 检查点
```bash
node lab_cp.js list <labId>     # 看 i / vis / 当前 Score
node lab_cp.js click <i> <labId>
```
- 一个 lab 通常 3–4 个 checkpoint；按手册顺序逐个做大项再点。
- `Score: 100 / 100` + `Assessment Completed!` + `N m left` 即满分。

### Step 5 · End Lab + Survey
```bash
node lab_end.js <labId>
```
- 结束后等 3–5 秒；用 `course_status.js` 看 lab 是否变 YES、Completion 是否解锁。
- 若 Survey 解锁：打开 `https://partner.skills.google/paths/<pathId>/course_templates/<cid>/course_surveys/0` 再跑：
  ```bash
  node survey.js
  ```

### Step 6 · 核验
```bash
node path_status.js <pathId>   # 期望 COUNT N YES N HEADER_COMPLETED=true
```

---

## 4. 可复用实验配方

### 配方 A · GENAI159 / Agent Identity 与 Auth Manager（lab 693938）
核心链路：scaffold → 配 auth provider → deploy Agent Runtime（带 agent identity）→ 绑 IAM → 跑 3LO OAuth。

1. 启服务 + scaffold：
   ```bash
   gcloud services enable aiplatform.googleapis.com iam.googleapis.com agentidentity.googleapis.com agentidentitycredentials.googleapis.com
   uvx google-agents-cli@1.5.0 setup
   uvx google-agents-cli@1.5.0 create secure-agent-demo --prototype --yes
   cd secure-agent-demo
   uv add "google-adk[agent-identity,gcp,otel-gcp,mcp]~=2.6.0" "google-agents-cli==1.5.0" "mcp>=1.24.0,<2.0.0"
   ```
2. `gcloud auth application-default login`（Cloud Shell 里输 Y → 打开 OAuth URL → 选学生账号 → Allow → 复制 code 回终端）。
3. 创建 auth provider（`gcloud alpha agent-identity auth-providers create <name> --project=... --location=<region> --three-legged-oauth-authorization-url=... --three-legged-oauth-token-url=...`），`describe` 拿到 `redirectUrl`（`https://agentidentitycredentials.googleapis.com/v1/projects/<p>/locations/<r>/authProviders/<name>/oauthcallback`）。
4. 去门户 `/developers` 注册 OAuth App：Application Name + 上述 redirect URL → 拿 `Client ID` / `Client Secret` → `gcloud alpha agent-identity auth-providers update <name> ... --three-legged-oauth-client-id=... --three-legged-oauth-client-secret=...`。
5. `uv run agents-cli scaffold enhance --deployment-target=agent_runtime` → `uv lock` → 把 `agents-cli-manifest.yaml` 的 region 改成目标 region → 必要时替换 `app/app_utils/reasoning_engine_adapter.py`（手册提供体）→
   ```bash
   uv run agents-cli deploy --agent-identity --project="<proj>" --region="<region>" --update-env-vars="OAUTH_CONTINUE_URI=${DEV_URL}/validateUserId"
   ```
   成功输出：`✅ Deployment successful!` + `Agent Runtime ID: projects/<num>/locations/<region>/reasoningEngines/<id>`。
   - 若 `agents-cli deploy --status` 报 `No pending deployment operation found`：说明部署已完成，别等。
6. IAM 绑定（**关键**，checkpoint 判分点）：
   ```bash
   gcloud projects add-iam-policy-binding <proj> \
     --role='roles/agentidentity.user' \
     --member="principal://agents.global.org-<ORG_ID>.system.id.goog/resources/aiplatform/projects/<PROJECT_NUMBER>/locations/<REGION>/reasoningEngines/<REASONING_ENGINE_ID>" \
     --condition=None
   ```
   - `ORG_ID` 常拿不到（`gcloud organizations list` 可能为空，项目 parent 是 folder 无权查）。可在同项目/历史输出里找真实 org id（形如 `org-<12位数字>`）；部署输出里的 service account 不含 org，但 `principal://agents.global.org-...` 这个格式必然出现。
7. Task8/9 客户端 + 3LO：
   - clone `adk-python` → venv → 装依赖 → 启动 FastAPI（uvicorn）→ 本地 Web Preview 8501 打开。
   - **坑**：仓库自带 `main.py` 的 `/list_agents` 可能调 `client.runtimes`，与锁定 SDK 不兼容（`'Client' object has no attribute 'runtimes'`）。用手册提供的 REST 版 `main.py` 替换即可。
   - UI 配置 Project ID / Location → Load Remote Agents → Select Engine → 保存 → 发一条消息触发 3LO → 页面出现 `Open login window` → 点开授权弹窗 → `Authorize` → 回调 `/validateUserId` 显示 `Authorization successful!` → 关闭弹窗 → 再发查询（如 "Can you tell me my DevOps profile details?"）验证工具调用成功 → checkpoint 满分。

### 配方 B · GENAI085 / ADK Agent 接 Gemini Enterprise（lab 143743）
1. `gcloud storage cp -r gs://<bucket>/adk_to_ge .` → `pip install -r adk_to_ge/requirements.txt` → 写 `.env`。
2. `adk deploy agent_engine --display_name "..." ...` 部署到 Agent Engine；Cloud Shell 可能断连，Reconnect 后看 `Created agent engine: projects/.../reasoningEngines/...`。
3. OAuth consent screen（Internal）+ OAuth Web client（redirect URIs 含 `vertexaisearch.cloud.google.com/oauth-redirect` 与 `/static/oauth/oauth.html`）。
4. Gemini Enterprise 应用（`/gemini-enterprise` → Apps → Create app）→ 配 Custom agent（指向 Agent Engine）→ 配 Authorization（OAuth）+ User permissions（Agent User）。
5. Identity 页选 `Use Google Identity` → 滚动到 `Confirm Workforce Identity` → scrollIntoView + DOM click（按钮可能 disabled-interactive 且视口外）。
6. 在 Gemini web app 里聊天触发 OAuth 授权（popup 里 Allow 需 scroll+DOM click），随后下几条手册要求的查询（schema、最近 5 条、平均、插入新记录、显示今天的记录）验证。
7. checkpoint 若报 `Please configure Google Identity and confirm Workforce Identity`：回 `/overview/identity` 重新选 Google Identity 并点 Confirm。

### 配方 C · 690169 / Improve Agent Search Findings
- BigQuery 建表/结构化数据 → AI Applications（`gen-app-builder/engines`）数据存储 + App → Schema 字段映射（如 `Name -> title`、`Description -> description`）→ Custom search app → Configure fields in results → Serving control（如 `GitHubSeverity: ANY("CRITICAL","HIGH")`）→ checkbox 1–4 → End Lab。
- UI 元素多有 `formcontrolname` 属性（如 `input[formcontrolname=companyName]`），比 `name`/`placeholder` 稳。
- cdk overlay / snackbar 会拦截点击：先 `Escape` 关闭，再用 DOM `click()` 或原生 setter 赋值。

### 配方 D · 视频/文档/Quiz（省时）
- 视频 / `html_bundle` 可不看完，点 `Next` 或不影响进度地推进；以目录勾选/进度变化为准。
- Quiz：先看通过线和允许次数，逐题作答，提交后核对 `Passed` / 分数；未通过按反馈纠正再答（题目选项可能重排）。

---

## 5. 踩坑对照表

| 症状 | 可能原因 | 解法 |
|---|---|---|
| `labs/<id>` 找不到页面（`NO LAB PAGE`） | 该 tab 被关或 `goto` 覆盖 | 重新打开 lab session URL；`newtab` 到 `course_sessions/.../labs/<id>` |
| `course_sessions` URL 被重定向到 `course_templates` | 会话已结束/过期 | 以页面最新状态为准；重新 Start Lab |
| `ECONNREFUSED 127.0.0.1:9333` | 守护进程未就绪或已 quit | 等 `DAEMON_READY`；重新后台启动 `stu.js` |
| `connectOverCDP timeout` | 并发连接/标签页过多 | 复用守护进程，不再新建连接；关闭多余 tab |
| Cloud Shell 输入没反应 | 连接断开（`connection ... was lost`） | 实时查 `Reconnect` 坐标并 clickxy，等 8s 再输入 |
| `base64: invalid input` | 长命令拼接串行 | 拆成单条发、中间 sleep，发完 `wc -l` 校验 |
| 终端停在上一行无新输出 | 输入未聚焦 | 先 `click textarea.xterm-helper-textarea` 再 type（`cmd.js` 已处理） |
| `Check my progress` 点不动 | 按钮在视口外/不可见 | `scrollIntoViewIfNeeded()` 后按 boundingBox 中心鼠标点击；用 `list` 的 `vis` 判断 |
| checkpoint 返回 `Not quite` | 漏做该 Task 的某子步骤 | 读失败提示 + 手册对应 Task，逐项补齐再点 |
| `End Lab` 后确认框点不到 | 确认按钮 bounding rect 在视口外/宽 0 | `ql-button#js-are-you-sure-button` 的 DOM click 兜底；也可检查课程菜单是否已变 YES |
| `ql-button#submit` 点不动 | shadow root 内 button.click 无效 | 用 `getBoundingClientRect()` 中心坐标真实点击 |
| 下拉 `mat-option` 点不到/拦截后面的按钮 | `cdk-overlay-backdrop` 未关 | 用 DOM `o.click()` 选项，等 overlay 关闭再做下一步 |
| 全局搜索框误填了值 | 选择器命中了页面顶部搜索 | 用 `formcontrolname` / `aria-label` 精确 selector |
| `Allow` / `Confirm Workforce Identity` 点不到 | popup 视口小（500×600） | `scrollIntoView({block:'center'})` + DOM `click()` |
| `/gemini/apps` 404 | 路径变更 | 从 console 搜索 Gemini Enterprise，走 `/gemini-enterprise` → Apps |
| 作业判定提示 Google Identity 未配置 | 只选了 radio 没点 Confirm | 回 identity 页重选并 Confirm，出现 "Authentication configurations have been updated successfully." |
| 一个 lab 的 `--member` 里 `ORG_ID` 是占位符 | 手册未替换 | 用真实 `org-<数字>`；从历史命令输出找，或 `gcloud projects describe` 的 parent（folder 场景需另找） |
| 多学生账号切换后旧进程占端口 | 端口被占用 | 先 `quit` 旧守护进程或换端口 |

---

## 6. 脚本速查

| 脚本 | 用法 | 说明 |
|---|---|---|
| `_pw.js` | 内部 `require('./_pw')` | 自动探测 `playwright-core` 位置（可用 `PLAYWRIGHT_CORE_DIR` 覆盖） |
| `cdp.js` | `connect()/allPages()/findPage()` | CDP 连接与页面查找（`CDP_URL`/`CDP_PORT` 可覆盖） |
| `stu.js` | `node stu.js <email> <pass> <project> [port]` | 学生账号登录 + Cloud Shell 守护（默认 9333） |
| `uid.js` | `node uid.js [port]` | 学生 UI 页面守护（默认 9336） |
| `auth.js` | `node auth.js [port]` | OAuth 弹窗守护（默认 9337） |
| `sd.js` | `node sd.js '<json>' [port]` | 向守护进程发一条操作 |
| `sdeval.js` | `node sdeval.js <exprFile> [port]` | 从文件读表达式 eval |
| `cmd.js` | `node cmd.js <cmdFile> [waitMs] [rows] [port]` | 向 Cloud Shell 终端输入并读回显 |
| `path_status.js` | `node path_status.js <pathId>` | 路径活动完成状态 + `HEADER_COMPLETED` |
| `course_status.js` | `node course_status.js <courseTemplateId> <pathId>` | 课程内活动（含 LOCKED）状态 |
| `lab_cp.js` | `node lab_cp.js list|click <idx> [labId]` | 列出/点击 Check my progress |
| `lab_end.js` | `node lab_end.js [labId]` | End Lab → 五星 → 提交 → 处理确认框 |
| `survey.js` | `node survey.js [url]` | 填并提交课程 Survey |
| `oauth.js` | `node oauth.js [urlHint]` | 点击 OAuth 同意页 Authorize/Allow |

---

## 7. 纪律
- 只用平台正常操作，不伪造进度、不调隐藏评分接口、不改数据库。
- 不把密码/令牌/临时登录链接写进 skill 或长期文件；凭据从 lab 面板现取现用。
- 不同 lab 是独立临时项目，OAuth / IAM / 部署配置**不能跨 lab 沿用**。
- `Certifications 0` 属账号侧绑定（CM Connect，同一邮箱），不是课程内可点活动；课程已完成以路径全 YES + 课程 Completion/Survey YES 为准。
