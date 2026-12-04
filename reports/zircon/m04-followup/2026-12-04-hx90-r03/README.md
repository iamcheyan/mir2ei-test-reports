# M04 邮件发送与收取复测

- 记录时间：2026-12-04 20:57 JST。
- 平台：hx90，PC Godot 4.6.3 Mono；客户端与服务端基线 Zircon `7e84b360`。
- 环境：复用当前 loopback 测试服和 QaDecA/B/C；未重启服务或客户端，只使用合成邮件和 QA 角色。
- 前轮：[M04 续测 r01](../2026-12-04-hx90-r01/README.md)、[界面遮挡复测 r02](../2026-12-04-hx90-r02/README.md)。本轮不重复公开 QuestTracker 遮挡截图；A 发送前截图中该面板已不再可见。

## 结果

| 用例 | 结果 | 预期 | 实际 |
|---|---|---|---|
| B → C 纯文本邮件 | FAIL | C 收件箱出现 B 的邮件 | B 编辑 `QaDecC`、主题 `ai_20261204`、正文 `M04 synthetic B to C`，无附件。点击发送两次后编辑页仍保留内容且无确认或错误；C 收件箱列表为空。见 [编辑前](screenshots/B-before-send.png)、[再次发送后](screenshots/B-after-send.png)、[C 收件箱](screenshots/C-inbox-after-B-send.png)。 |
| A → B 纯文本邮件 | FAIL | B 收件箱出现 A 的邮件 | A 编辑 `QaDecB`、主题 `M04AB01`、正文 `M04 synthetic A to B`，无附件。点击发送并按 Enter 后编辑页仍保留内容且无确认或错误；B 收件箱列表为空。见 [编辑前](screenshots/A-before-send.png)、[发送后](screenshots/A-after-send.png)、[B 收件箱](screenshots/B-inbox-after-A-send.png)。 |

## 结论与范围

两端均未观察到邮件送达；本轮不判定根因是发送控件、客户端请求还是服务端处理。失败截图证明当前 UI 中没有发送确认且接收列表为空，不代表附件、金币或离线邮件已测。

客户端按键映射中 QuestTracker 为 `L`，`F9` 是第九技能；B/C 邮箱可用逗号打开。A 端发送前截图已无 QuestTracker 遮挡。本轮不公开前轮遮挡图副本。

## 隐私与下一步

所有公开截图逐张审核：仅含 QaDecA/B/C、合成主题/正文和游戏界面；未见凭据、私人聊天、原始日志或数据库。继续 M04 跨地图频道/私聊与黑名单移除恢复；邮件送达问题保留为 FAIL，后续只有新实测结果才追加新轮次。