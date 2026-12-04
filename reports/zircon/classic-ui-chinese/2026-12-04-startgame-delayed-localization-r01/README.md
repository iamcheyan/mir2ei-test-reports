# StartGame Delayed 冷却提示：实屏验收

- 日期：2026-12-04，UTC
- 结果：`PASS`
- 客户端与服务端源码：Zircon `fix/npc-dialog-layout-20261202`，提交 `4b5da94844f6186b233a6a3a61cd1f140a323467`
- 平台/客户端：Linux 6.12.108 x86_64，Godot 4.6.3 Mono PC 经典 UI，800×600，中文
- 测试数据：临时 Users.db 中的合成账号与角色 `DelayedTest`；凭据未写入报告
- 计划：[初始计划](https://github.com/iamcheyan/mir2ei-test-reports/blob/zircon-mail-notfound-errors-2026-12-04/plans/zircon/startgame-delayed-localization.md)，冷却窗口修订见同一计划文件

## 隔离条件

- ServerCore 从临时 Git worktree 构建并运行在临时输出根，System.db 使用只读副本，Users.db 为临时数据。
- `RelogDelay=00:20:00` 仅用于本轮，以保持上次成功进入游戏的角色在再次开始时仍处于冷却期。
- 游戏与用户统计端口仅监听回环地址；客户端只连接本地服务。
- 运行结束时客户端和服务端均已停止；报告不包含端口、PID、临时路径、原始日志或数据库。

## 实屏步骤与结果

| 用例 | 操作 | 结果 |
|---|---|---|
| T01 | GUI 注册账号、创建 `DelayedTest`，首次点击“开始游戏” | `PASS`；服务端完成 StartGame，客户端进入游戏并显示欢迎提示；确认后进入游戏世界 |
| T02 | 关闭首个客户端；重启服务后用第二个 GUI 客户端登录，并在冷却期内再次点击“开始游戏” | `PASS`；客户端收到 `StartGameResult.Delayed`，选角页显示“冷却中, 3秒后重试...”，角色仍停留在选角页。3 秒自动重试继续收到 Delayed，没有再次进入游戏 |

## 文案与证据

- 中文：`冷却中, 3秒后重试...`
- 英文回退：`Cooling down, retry in 3 seconds...`
- [首次 StartGame 欢迎提示](screenshots/STARTGAME-delayed-first-start-welcome-800x600.png)
- [Delayed 中文状态](screenshots/STARTGAME-delayed-status-zh-800x600.png)

两张截图均来自真实客户端窗口并逐张检查：没有凭据、账号 ID、私人资料或内部连接信息。T02 状态截图显示角色列表仍在，未进入游戏场景，也没有执行游戏内动作。

## 结论

StartGame 的 Delayed 冷却结果可在经典 PC 流程中到达，提示在中文界面正确显示；自动重试期间选角界面保持可见，服务端冷却仍未结束时不会进入游戏。
