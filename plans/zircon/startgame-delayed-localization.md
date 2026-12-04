# StartGame Delayed 冷却提示：实屏验证计划

- 目标与范围：真实 loopback ServerCore 在角色上次登录后冷却期内返回 `StartGameResult.Delayed`，核对经典选角页是否显示中文状态“冷却中, 3秒后重试...”。不修改角色或物品状态，不连接远程服。
- 对应源码版本或分支：Zircon `fix/npc-dialog-layout-20261202`，提交 `4b5da94844f6186b233a6a3a61cd1f140a323467`。
- 测试环境、客户端数量、角色与数据准备：临时 Git worktree 和 ServerCore 输出根；System.db 只读副本、临时 Users.db；服务端仅绑定 `127.0.0.1`。一个 GUI 注册的合成账号与角色。Server.ini 的 `RelogDelay=00:20:00` 只用于本轮，确保已成功进入游戏的角色仍处于冷却期。凭据存权限 0600 的临时文件，仅在客户端 GUI 输入，不放命令行或报告。
- 执行顺序、分工及前置条件：核对服务进程工作目录、回环监听与临时数据库路径；GUI 注册、登录并创建角色；第一次 StartGame 成功并进入游戏；关闭该客户端，启动第二个 GUI 客户端登录并在 20 分钟冷却期内点击“开始游戏”；在客户端自动重试前捕获选角页状态和服务端 Delayed 回包；停止服务并清理临时文件。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| T01 | 第一次登录后开始游戏 | ServerCore 返回 Success，客户端进入游戏 | 脱敏服务端/客户端状态摘要 |
| T02 | 关闭客户端并在 20 分钟冷却期内重登，再次开始游戏 | ServerCore 返回 Delayed；经典选角页显示“冷却中, 3秒后重试...”并保持选角状态 | 自动重试前的客户端截图及脱敏回包摘要 |

T01 与 T02 均需真实 GUI 和服务端回包；静态字符串不算通过。若冷却结果或中文提示未出现，按实况记录 FAIL；若隔离条件不能证明，记录 BLOCKED。报告交付到 `reports/zircon/classic-ui-chinese/2026-12-04-startgame-delayed-localization-r01/`。