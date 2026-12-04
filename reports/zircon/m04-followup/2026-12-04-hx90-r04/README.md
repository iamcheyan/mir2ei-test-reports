# M04 黑名单移除与解除后私聊复测

- 记录时间：2026-12-04 21:50 JST。
- 平台：hx90，PC Godot 4.6.3 Mono；客户端与服务端基线 Zircon `7e84b360`。
- 环境：复用当前 loopback 测试服与 QaDecA/B/C；未重启服务或客户端，只操作 B 的 QaDecA 屏蔽项。
- 前轮：[M04 续测 r01](../2026-12-04-hx90-r01/README.md)、[邮件 UI 阻塞 r02](../2026-12-04-hx90-r02/README.md)、[邮件送达复测 r03](../2026-12-04-hx90-r03/README.md)。没有重复发布 QuestTracker 遮挡截图。

## 结果

| 用例 | 结果 | 实际 |
|---|---|---|
| B 移除 QaDecA 屏蔽 | PASS | B 的屏蔽页先显示 QaDecA；按普通界面行操作后，屏蔽列表变为空。见[移除前](screenshots/B-blocklist-before.png)与[移除后](screenshots/B-blocklist-empty-after.png)。 |
| 移除后恢复私聊 | BLOCKED | B 通过 `/QaDecA M04-Unblock-20261204` 发送合成私聊；B 的聊天视图显示发出命令且无拒绝提示。A 随后打开聊天视图，但未显示该消息。见[A 的接收视图](screenshots/A-whisper-view-after.png)。因此无法确认解除后的实际送达。 |

## 隐私与证据

公开截图逐张审核，仅显示 QaDecA、空屏蔽列表和 A 的空聊天视图；未见凭据、私人聊天内容或其他联系人。B 的发送后截图含无关公共/状态行，仅留本地，未上传。没有复用前轮 QuestTracker 遮挡图。

## 下一步

M04 跨地图频道/私聊仍待测；邮件收发继续记录为 FAIL。解除后私聊只保留为 BLOCKED，未进一步探索聊天过滤设置。