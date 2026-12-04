# 测试报告 · Zircon / PC 经典界面 / 选角页断线提示

- 执行日期和时区：2026-12-04，JST（UTC+09:00）
- 客户端源码 SHA：`ca57a38275cf6b94bbdf1892ee10329b12abe2f9`；服务端源码 SHA：`442b1ee65011f996019d4bc31d09b41403c3951e`
- 平台、版本、模式和数据类型：Linux x64；Godot 4.6.3 PC 经典模式；800×600 X11/Xvfb；临时 loopback ServerCore 与只读 System.db 副本；合成账号，无角色。该无角色流程未生成持久 Users.db 文件，账号状态只在服务端进程内。
- 对应计划：[选角页断线提示测试计划](../../../../plans/zircon/selectscene-disconnect-localization.md)；本模块无上一轮报告。
- 本次结论：选角页服务端断线提示中文实屏 PASS。

| 用例 | 类型 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|---|
| SELECT-DISCONNECT-ZH-01 | 实机 / 静态 | GUI 注册、登录到无角色的选角页；停止本轮临时 ServerCore；截取断线状态。 | 显示 `与服务器的连接被断开。`，状态标签为“连接已断开”，开始/创建/删除控件禁用。 | 客户端显示 `与服务器的连接被断开。` 与“连接已断开”；角色操作控件变暗。`SelectScene.ShowDisconnected()` 源码同时禁用开始、创建和删除控件。 | PASS | [800×600 断线提示](screenshots/SELECTSCENE-disconnect-zh-800x600.png) |
| SELECT-DISCONNECT-ISOLATION-01 | 实机 / 静态 | 核对服务端 cwd、监听地址、数据库打开路径；停服。 | 只使用 loopback 与临时数据库。 | ServerCore 只监听 127.0.0.1；`strace openat` 确认 System.db 从临时隔离根读取。本轮未生成持久 Users.db，账号状态未写入持久数据库；停服后监听释放。账号通过 GUI 注册，无角色创建；未使用账号密码命令行参数。 | PASS | 本机进程与 socket 核验；不公开内部路径、PID、端口或原始日志。 |
| SELECT-DISCONNECT-BUILD-01 | 构建 / 静态 | 使用此前已构建的客户端版本和本轮临时 ServerCore 进入选角流程。 | 客户端收到断开事件并呈现 SelectScene 错误状态。 | ServerCore 临时构建成功，0 警告/错误；客户端源码 `ca57a382` 已构建通过，0 错误、6 个既有警告。源码 `LegacyEiText.ConnectionLost` 提供中文提示，`SelectScene.ShowDisconnected()` 设置状态文本并禁用角色操作。 | PASS | `GodotClient/Scripts/LegacyEiText.cs`、`GodotClient/Scripts/SelectScene.cs` |

## 截图和证据

截图对应选角页失去服务端连接后的真实客户端状态。画面不含凭据、账号标识或角色名。

## 问题、阻塞和复测

该用例仅覆盖服务端在选角页断开连接。StartGame 失败结果码及登录页连接拒绝/认证错误不属于本轮；其中 StartGame 欢迎成功提示已单独实屏验收。计划预期的 Users.db 在无角色断线流程中未物化，测试账号状态只存在于临时服务端进程内；未触及任何现有或外部数据库。