# 测试报告 · Zircon / PC 经典界面 / 邮件不存在收件人提示 r02

- 执行日期和时区：2026-12-04，JST（UTC+09:00）
- 客户端源码 SHA：`ca57a38275cf6b94bbdf1892ee10329b12abe2f9`；服务端源码 SHA：`442b1ee65011f996019d4bc31d09b41403c3951e`
- 平台、版本、测试模式和数据类型：Linux x64；Godot 4.6.3 PC 经典客户端；800×600 X11/Xvfb；临时 loopback ServerCore、System.db 只读副本与可丢弃 Users.db；合成账号、角色和邮件文本；无外部邮件服务。
- 对应计划与上一轮报告：[测试计划](../../../../plans/zircon/mail-notfound-error-localization.md)；[r01（语言选择阻塞）](../2026-12-04-mail-notfound-error-localization/README.md)。
- 本次结论：中文与英文 MailNotFound 均通过真实客户端发送；附件安全区分支仍因正常 UI 不可达而跳过。

| 用例 | 类型 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|---|
| MAIL-NOTFOUND-EN-01 | 实机 | 经典客户端以 English 语言连接 loopback ServerCore，打开 Communication → Write Mail；发送到 `NoSuchMailPeer`，金币 0、无附件。 | `NoSuchMailPeer does not exist.` | 红色系统消息逐字显示 `NoSuchMailPeer does not exist.`。 | PASS | [英文错误提示](screenshots/mail-notfound-en-pass-800x600.png) |
| MAIL-NOTFOUND-ZH-01 | 实机 | 断开后以 Chinese 语言重新连接同一隔离服务，发送同一不存在收件人请求，金币 0、无附件。 | `NoSuchMailPeer不存在` | 红色系统消息逐字显示 `NoSuchMailPeer不存在`。 | PASS | [中文错误提示](screenshots/mail-notfound-cn-pass-800x600.png) |
| MAIL-NOTFOUND-DB-01 | MirDB 回读 | 两个请求完成并停服后，复制 Users.db 并以 `BackUp=False` 读取 `MailInfo` 集合。 | 不创建邮件记录。 | `MailInfo` 数量为 0；回读副本与停服后的原始临时库 SHA-256 相同。 | PASS | 本机回读；不公开数据库或原始输出。 |
| MAIL-SAFEZONE-01 | 静态 | 核查客户端附件入口和服务端安全区拒绝分支。 | 不绕过 UI 发送伪造附件包。 | `CommunicationDialog.TryRouteItem()` 在安全区外拒绝将背包物品加入附件，因此正常客户端 UI 不能触发 `MailSendSafeZone`。未构造附件包。 | SKIPPED | `GodotClient/Controls/CommunicationDialog.cs`、`ServerLibrary/Models/PlayerObject.cs` |
| MAIL-ISOLATION-01 | 实机 / 静态 | 核对监听地址、工作目录、数据库打开路径并停止进程。 | 只使用 loopback 与可丢弃数据库。 | ServerCore 只监听 127.0.0.1；`strace openat` 确认 System.db、Users.db 及备份均来自临时隔离根。测试使用一个隔离服务和两个先后连接的语言会话；服务端 `SConnection.Language` 按连接保存，两个结果互不覆盖。 | PASS | 本机运行时核验；不公开内部路径、PID、端口或原始日志。 |
| CLIENT-LANGUAGE-01 | 构建 / 实机 | 构建客户端并分别以 `--lang ENGLISH`、`--lang CHINESE` 进行登录和邮件发送。 | 握手语言与客户端已选语言一致；默认仍为 Chinese。 | `dotnet build GodotClient/ZirconClient.csproj` 成功，0 错误、6 个既有警告；ServerCore 临时构建成功，0 警告/错误。握手现在发送 `AutoLoginArgs.Language ?? ClientSettings.Language ?? "Chinese"`；EN/CN 实屏响应均与选择一致。 | PASS | 源码：`GodotClient/Network/ServerConnection.cs`；上方双语截图。 |

## 截图和证据

两张截图对应两个语言会话的真实邮件发送结果。收件人是测试占位名，主题/正文为合成测试文本；画面不包含凭据、真实个人资料或私人聊天。每次请求均为 0 金币、无附件。

## 问题、阻塞和复测

r01 的英文阻塞已由握手语言选择修复。`ServerConnection.Process(G.GoodVersion)` 现按 `AutoLoginArgs.Language`、`ClientSettings.Language` 的优先级发送语言，空值回落到 `Chinese`；默认 `ClientSettings.Language` 为 `CHINESE`。复测通过后仍保留 `MailSendSafeZone` 的 SKIPPED 状态，因为正常 UI 会阻止在安全区外添加背包物品；没有伪造网络包或调用 SMTP。