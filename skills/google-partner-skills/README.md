# Google Skills for Partners 课程助手

把 [Google Skills for Partners](https://partner.skills.google/) 的学习路径、课程或实验链接发给 Codex，就能用 `$google-partner-skills` 从当前进度继续。默认使用内置浏览器，跳过已完成的活动。

## 功能

- **视频和文档**　按页面提示点击 **Next**，检查课程目录是否已记录进度。
- **Quiz**　按题目要求作答并提交，核对通过状态，在允许的次数内根据反馈重试。
- **实操实验**　使用本次实验提供的临时学生账号登录，核对项目和区域，按任务顺序操作。逐项检查得分，优先排查缺分原因，最终成绩以平台显示为准。

## 安装到 Codex

将下面这句话发给 Codex，安装一次即可。

```text
请用 $skill-installer 安装 https://github.com/WebeyePR/webeye-skills/tree/main/skills/google-partner-skills
```

也可以手动安装。下载仓库后，将整个 `skills/google-partner-skills` 文件夹复制到 `~/.codex/skills/`。如果设置了 `CODEX_HOME`，请复制到 `$CODEX_HOME/skills/`。

重启 Codex，输入 `$google-partner-skills` 检查能否选中技能。首次使用时，在内置浏览器登录自己的合作伙伴课程账号。实验学生账号由助手在实验开始后自行登录，无需在聊天中发送密码。

## 使用示例

**继续学习路径**（将链接换成自己的学习路径）

```text
$google-partner-skills 继续完成 https://partner.skills.google/paths/83 ，只做未完成的必修活动。请直接用各实验配发的临时学生账号登录官方控制台，授权同一账号的 Cloud Shell 执行课程命令。
```

**完成指定课程的实验**

```text
$google-partner-skills 完成 https://partner.skills.google/paths/83/course_templates/749 下所有未完成的实验，包括选修，最后汇总得分。
```

**排查正在计时的实验**

```text
$google-partner-skills 当前实验是 90/100，请检查 Task 2 的缺分原因，按课程要求补做并重新评分，不要重开实验。
```

实验启动后会计时，部分实验会消耗点数。只想了解进度时，可以明确说“只检查进度，不启动实验”。

助手默认连续执行，自行处理临时账号登录、普通欢迎提示、地区偏好、已授权的 Cloud Shell 连接、实验配置和断线恢复。普通地区偏好没有默认值时选第一个有效项。遇到需要本人确认的协议、验证或超出授权范围的操作时，助手只会询问必要事项，随后从当前进度继续。
