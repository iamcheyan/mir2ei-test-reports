# 测试报告 · Zircon / PC 经典界面 / StartGame 欢迎提示

- 执行日期和时区：2026-12-04，JST（UTC+09:00）
- 客户端源码 SHA：`ca57a38275cf6b94bbdf1892ee10329b12abe2f9`；服务端源码 SHA：`442b1ee65011f996019d4bc31d09b41403c3951e`
- 平台、版本、模式和数据类型：Linux x64；Godot 4.6.3 PC 经典模式；800×600 X11/Xvfb；临时 loopback ServerCore、只读 System.db 副本和可丢弃 Users.db；GUI 合成账号/角色。
- 对应计划： [StartGame 欢迎提示测试计划](../../../../plans/zircon/startgame-welcome-localization.md)；本模块无上一轮报告。
- 本次结论：StartGame 成功后的中文欢迎提示实屏 PASS。

| 用例 | 类型 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|---|
| STARTGAME-WELCOME-ZH-01 | 实机 / 静态 | 通过 GUI 注册并登录临时账号，在选角页创建一个合成角色并点击“开始游戏”；在关闭公告前截取画面。 | StartGame 成功后显示 `欢迎来到传奇3，请开启你的游戏之旅吧！`，无英文 `Welcome to Zircon Server.` 或 Hangul。 | 服务端返回 `StartGameResult.Success`，经典 F0 欢迎公告显示 `欢迎来到传奇3，请开启你的游戏之旅吧！`。公告关闭后客户端进入可玩场景。 | PASS | [800×600 欢迎公告截图](screenshots/STARTGAME-welcome-zh-800x600.png) |
| STARTGAME-ISOLATION-01 | 实机 / 静态 | 核对 ServerCore cwd、监听地址和数据库打开路径；停服后确认端口释放。 | 只使用 loopback 与可丢弃数据库。 | ServerCore 只监听 127.0.0.1；`strace openat` 确认 System.db、Users.db 均来自本轮临时隔离根。使用合成账号，不传账号/密码命令行参数；关闭服务后确认监听释放。 | PASS | 本机运行时核验；不公开内部路径、PID、端口或原始日志。 |
| STARTGAME-BUILD-01 | 构建 / 静态 | 使用握手语言修正后的客户端和 ServerCore 进入完整登录、建角与 StartGame 流程。 | 客户端/服务端可运行至成功开始游戏。 | ServerCore 临时构建成功，0 警告/错误。客户端 `ca57a382` 已在邮件双语复测中构建成功，0 错误、6 个既有警告；本轮复用该构建运行完整 GUI 登录和 StartGame。 | PASS | 源码：`ServerLibrary/Models/PlayerObject.cs`、`ServerLibrary/Envir/Translations/ChineseMessages.cs`、`GodotClient/Network/ServerConnection.cs` |

## 截图和证据

截图在欢迎公告仍打开时捕获，显示客户端视角的 StartGame 通知。画面不含登录字段、凭据或角色名。

## 实现依据

`PlayerObject.StartGame()` 成功后按连接语言调用 `con.Language.Welcome`。中文资源为 `欢迎来到传奇3，请开启你的游戏之旅吧！`，英文资源为 `Welcome to Zircon Server.`。客户端握手现按 `AutoLoginArgs.Language` / `ClientSettings.Language` 选择服务器语言，中文连接实屏显示了对应文案。