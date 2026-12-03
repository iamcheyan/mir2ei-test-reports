# M04 三端私聊 · PC 经典界面

2026-12-04 JST，hx90 / Linux，Godot 4.6.3 Mono，客户端与服务端同为 Zircon `7e84b360`。使用 Debian 工作区的游戏数据库、原账号库和 808 张服务端地图，在 hx90 的 `~/development/zircon` 启动。使用三个新注册的普通测试角色。旧部署目录中的数据库独立保留。

| 用例 | 操作与预期 | 实测 |
|---|---|---|
| M00 三端入场 | 注册、建角并在比奇县同屏 | PASS，三个 PC 窗口进入同一地图并显示彼此 |
| M04 A → B | 从 A 输入 `/QaDecB M04-Alpha-914`，A 显示发出，B 显示收到 | PASS，[A](screenshots/A.png) 与 [B](screenshots/B.png) |
| M04 B → A | 从 B 输入 `/QaDecA M04-Bravo-572`，B 显示发出，A 显示收到 | PASS，[B](screenshots/B.png) 与 [A](screenshots/A.png) |
| M04 C 旁观 | C 同屏在线，A 再发普通聊天作为对照 | PASS，[C](screenshots/C.png) 显示 `M04-Public-836`，两条私聊均未出现 |
| M04 同图视野外 | B 离开 A 的视野后，A 发普通聊天和私聊 | PASS，[A](screenshots/range-A.png) 与 [C](screenshots/range-C.png) 显示普通聊天；[B](screenshots/range-B.png) 只收到私聊，C 未收到私聊 |
| M04 好友 | A 添加 B，检查 A 的列表 | PASS，A 列表显示 B 在线（[截图](screenshots/friend-added-A.png)）。反向添加未测。 |
| M04 黑名单 | B 屏蔽 A，A 再尝试私聊 | PASS，B 列表显示 A（[截图](screenshots/block-added-B.png)）；A 收到“无法找到角色”拒绝提示（[截图](screenshots/blocked-whisper-A.png)）。移除后复测未做。 |
| M04 邮件 | A 向 B 发送纯文本邮件，B 收件箱确认 | BLOCKED，本轮 UI 被任务追踪面板覆盖，输入未能可靠送入邮件字段；未发送邮件。 |
| M04 跨地图 | 跨图私聊及频道范围 | 待测，本轮未到达另一张地图。 |

截图为实际 PC 客户端画面，聊天内容为合成测试消息。
