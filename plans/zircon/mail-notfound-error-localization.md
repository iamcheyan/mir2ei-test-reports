# 测试计划 · Zircon / PC 经典界面 / 邮件收件人错误提示

- 目标与范围：在真正的邮件发送请求中核对 `MailNotFound` 的中文/英文动态错误文字。使用不存在的合成收件名 `NoSuchMailPeer`，正文与金币字段可填，附件留空。
- 附件安全区边界：`CommunicationDialog.TryRouteItem()` 在角色不处于安全区时拒绝把背包物品放入邮件附件。因此正常客户端无法触发服务端 `MailSendSafeZone` 分支；本轮不绕过 UI 直接发伪造附件包，该分支记 `SKIPPED`，只记录代码路径与双语资源。
- 源码分支与计划基线：Zircon `fix/npc-dialog-layout-20261202`，计划时源码 SHA `365f566a083d838e92d5d25c18e208faa699f4bc`。
- 测试环境：Linux；Godot PC 800×600；每种语言各用独立临时目录、只读 `System.db` 副本和全新临时 `Users.db`。ServerCore 仅绑定 127.0.0.1 的本轮专用端口，cwd 和实际打开的数据库文件必须从进程/监听信息核验。地图只读挂载。不得连接现有 Debug/ServerCore、远端服或调用 `login_game.sh all`。
- 账号与副作用：通过 loopback 创建仅存在于临时 Users.db 的合成账号/角色，凭据随机生成且不打印、不写报告。邮件内容使用合成文本；无附件、金币为 0。ServerCore `MailNotFound` 路径在创建 MailInfo 前返回；停服后确认没有 MailInfo。邮件是游戏内功能，不调用 SMTP。

| 用例 | 操作步骤 | 预期结果 | 证据 |
|---|---|---|---|
| MAIL-NOTFOUND-ZH-01 | 中文客户端登录临时 loopback 服，在通信窗“写邮件”页发送到 `NoSuchMailPeer`，不附加物品。 | 收到“`NoSuchMailPeer`不存在”；没有 MailInfo、金币或物品变化。 | 800×600 客户端截图和停服后的临时 Users.db 只读检查。 |
| MAIL-NOTFOUND-EN-01 | 英文客户端在另一套临时 DB/ServerCore 副本中执行同一请求。 | 收到“`NoSuchMailPeer` does not exist.”；没有 MailInfo、金币或物品变化。 | 800×600 英文截图和停服后的临时 Users.db 只读检查。 |
| MAIL-SAFEZONE-01 | 静态核查客户端附件路由与服务端拒绝分支。 | 附件在安全区外无法通过正常 UI 加入；该服务端防护提示记为 `SKIPPED`，不构造绕过客户端的附件包。 | `CommunicationDialog.TryRouteItem()` 与 `PlayerObject.MailSend()` 代码路径。 |
| MAIL-ISOLATION-01 | 启动前后核对每个 ServerCore 的 cwd、loopback 监听和实际数据库文件；结束后检查临时目录。 | 仅临时 ServerCore/Users.db 有写入，既有服务器和数据库不访问；测试端口停止监听，临时凭据、账号和目录清理。 | 本地隔离记录；公开报告不含 PID、端口、路径、账号或原始日志。 |

PASS 要求两种语言都由真实服务器拒绝回包并在 PC 客户端显示正确文本，且未创建邮件记录。附件安全区 UI 不可达则明确跳过。截图不得含登录表单、凭据、真实个人资料或私人聊天。