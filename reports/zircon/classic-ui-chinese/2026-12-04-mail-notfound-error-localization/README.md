# 测试报告 · Zircon / PC 经典界面 / 邮件不存在收件人提示

- 执行日期和时区：2026-12-04，JST（UTC+09:00）
- 客户端与服务端源码 SHA：`365f566a083d838e92d5d25c18e208faa699f4bc`
- 平台、版本、测试模式和数据类型：Linux x64；Godot 4.6.3 PC 客户端；800×600 X11/Xvfb；独立 loopback ServerCore 和可丢弃 Users.db；System.db 只读；合成邮件字段；无外部邮件服务。
- 对应计划与上一轮报告：[邮件错误提示测试计划](../../../../plans/zircon/mail-notfound-error-localization.md)；本模块无上一轮报告。
- 本次结论：中文 MailNotFound 实屏 PASS；英文运行时用例 BLOCKED（客户端实际向服务器选择了中文消息表）；附件安全区用例 SKIPPED（普通 UI 不可达）。

| 用例 | 类型 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|---|
| MAIL-NOTFOUND-ZH-01 | 实机 | 经典 PC 客户端在独立 loopback 服务内打开 Communication → Write Mail；向 `NoSuchMailPeer` 发送合成主题和正文，金币 0、无附件。 | 系统消息为 `NoSuchMailPeer不存在`；不创建邮件。 | 系统消息逐字显示 `NoSuchMailPeer不存在`。隔离 Users.db 的 MirDB 只读回读结果为 `MailInfo` 数量 0。请求没有附件、金币为 0。 | PASS | [中文错误提示截图](screenshots/mail-notfound-cn-pass-800x600.png) |
| MAIL-NOTFOUND-EN-01 | 实机 / 静态 | 使用独立 EN ServerCore，通过客户端写邮件页发送同一不存在收件人请求。为切换服务端语言，尝试经典设置入口及 `--zircon-ui --lang ENGLISH` 现代 UI。 | 系统消息为 `NoSuchMailPeer does not exist.` | 英文界面成功提交请求，但服务器回包仍为中文 `NoSuchMailPeer不存在`，因此该次不算英文消息验收。源码显示 `ServerConnection.Process(G.GoodVersion)` 固定发送 `C.SelectLanguage("Chinese")`；经典 `ConfigDialog.ApplyLegacyEiLayout()` 隐藏配置页和页签，无法从该界面切换语言。现代 UI 尝试停留在无可见控件的空白画面，未从该实例发送邮件。英文资源字串静态核对为 `{0} does not exist.`。 | BLOCKED | [英文界面收到中文回包](screenshots/mail-en-client-selected-chinese-800x600.png)；[现代 UI 空白画面](screenshots/modern-ui-language-selection-blank-800x600.png) |
| MAIL-SAFEZONE-01 | 静态 | 核查客户端附件路径与服务端拒绝条件。 | 不通过伪造包触发安全区拒绝分支。 | `CommunicationDialog.TryRouteItem()` 在安全区外拒绝把背包物品加入附件；`PlayerObject.MailSend()` 的 `MailSendSafeZone` 分支因此不能由正常 UI 触发。未构造附件包。 | SKIPPED | 源码：`GodotClient/Controls/CommunicationDialog.cs`、`ServerLibrary/Models/PlayerObject.cs` |
| MAIL-ISOLATION-01 | 实机 / 静态 | 核对服务端工作目录、监听地址和实际使用的数据库；停止客户端与服务端。 | 写入仅限可丢弃数据库，服务仅监听 loopback。 | 两套服务均在临时隔离根运行，只绑定 127.0.0.1；中文服务关闭后确认监听释放。测试邮件不使用 SMTP，不连接现有 Debug/ServerCore、远端服务器或 `login_game.sh all`。 | PASS | 本机运行时核验；出于隐私不公开内部路径、PID、端口或原始日志。 |

## 截图和证据

中文截图对应 MAIL-NOTFOUND-ZH-01，英文界面截图记录 MAIL-NOTFOUND-EN-01 的语言选择失败；截图只包含占位收件人和合成测试文本，无凭据、真实个人资料或私人聊天。

## 问题、阻塞和复测

英文运行时错误提示仍待验。当前经典 UI 没有可操作的语言选择入口，而 GoodVersion 握手路径固定发送中文语言包；传入 `--lang ENGLISH` 只影响客户端文案，不能覆盖该服务器选择。现代 `--zircon-ui` 尝试没有提供可见登录/设置控件，因此没有用它构造邮件请求。要完成英文实屏验收，需要可见且能向服务器发送 `SelectLanguage(English)` 的客户端路径。附件安全区拒绝分支保持 SKIPPED；普通 UI 会先阻止背包附件，未绕过该保护。
