# 测试报告 · Zircon / PC 经典界面 / StartGame 禁用提示

- 执行日期和时区：2026-12-04，JST（UTC+09:00）
- 客户端源码 SHA：`ca57a38275cf6b94bbdf1892ee10329b12abe2f9`；服务端源码 SHA：`442b1ee65011f996019d4bc31d09b41403c3951e`
- 平台、版本、模式和数据类型：Linux x64；Godot 4.6.3 PC 经典模式；800×600 X11/Xvfb；临时 loopback ServerCore、只读 System.db 副本与合成账号/角色。ServerLibrary 使用 MirDB `SessionMode.Users`，默认数据库根相对 `AppDomain.BaseDirectory/Database`，本轮服务端 base directory 位于临时根。
- 对应计划：[StartGame 禁用提示测试计划](../../../../plans/zircon/startgame-disabled-localization.md)；本模块无上一轮报告。
- 本次结论：StartGame 禁用结果中文提示实屏 PASS。

| 用例 | 类型 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|---|
| STARTGAME-DISABLED-ZH-01 | 实机 / 静态 | 临时 ServerCore 配置 `AllowStartGame=False`；GUI 注册并登录，创建一个合成角色，在选角页点击“开始游戏”。 | 服务端返回 `StartGameResult.Disabled`；经典 UI 显示 `无法开始游戏。`；取消提示后仍可操作选角页。 | 客户端日志确认收到 `StartGame 失败: Disabled`；错误对话框逐字显示 `无法开始游戏。`。点击确认后选角页保留，角色操作控件恢复可用。没有进入游戏世界。 | PASS | [StartGame 拒绝对话框（2×裁切）](screenshots/STARTGAME-disabled-zh-dialog-2x.png) |
| STARTGAME-DISABLED-ISOLATION-01 | 实机 / 静态 | 核对 ServerCore cwd、loopback 监听和数据库路径；停服确认端口释放。 | 只使用本轮可丢弃数据库与 127.0.0.1。 | ServerCore 只监听 127.0.0.1；`strace openat` 确认 System.db 从临时隔离根读取。源码确认 `SessionMode.Users` 默认将 Users 数据库解析到同一 `AppDomain.BaseDirectory/Database`；该 base directory 与 cwd 均为本轮临时根。停服后监听释放。账号通过 GUI 注册；未使用账号密码命令行参数。 | PASS | 本机进程与 socket 核验；不公开内部路径、PID、端口或原始日志。 |
| STARTGAME-DISABLED-BUILD-01 | 构建 / 静态 | 使用已构建客户端与本轮临时 ServerCore 进行 GUI 登录、建角和 StartGame 请求。 | 客户端与服务端可完成 Disabled 错误流。 | ServerCore 临时构建成功，0 警告/错误；客户端 `ca57a382` 已构建通过，0 错误、6 个既有警告。服务端 `SEnvir.StartGame()` 在 `AllowStartGame=False` 时发送 Disabled；客户端 `SelectScene.ShowStartGameResult()` 显示 `LegacyEiText.CannotStartGame`。 | PASS | `ServerLibrary/Envir/SEnvir.cs`、`GodotClient/Scripts/SelectScene.cs`、`GodotClient/Scripts/LegacyEiText.cs` |

## 截图和证据

2×裁切保留真实错误对话框及确认图标，未修改文字像素。画面不包含账号凭据或角色名。取消对话框后选角页保持打开，未进入游戏。

## 问题、阻塞和复测

本轮覆盖 `StartGameResult.Disabled`。`Deleted`、`Delayed`、`UnableToSpawn`、`NotFound` 等其它结果码尚未分别实屏验证；断线提示已在[选角页断线报告](../2026-12-04-selectscene-disconnect-localization/README.md)独立验收。没有提交物品/货币操作，也没有调用外部服务。