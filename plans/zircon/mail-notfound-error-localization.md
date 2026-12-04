# 测试计划 · Zircon / PC 经典界面 / 邮件收件人错误提示

- 目标与范围：通过当前客户端和本轮临时 loopback ServerCore，验证向不存在角色发送无附件邮件时，系统聊天中的 `MailNotFound` 动态文本。预期中文为“`NoSuchMailPeer`不存在”，英文为“`NoSuchMailPeer` does not exist.”。
- 附件安全区边界：`CommunicationDialog.TryRouteItem()` 在角色不处于安全区时拒绝把背包物品加入邮件；正常客户端无法触发服务端 `MailSendSafeZone` 分支。本轮不绕过 UI 发送伪造附件包，该分支记 `SKIPPED`。
- 源码分支与计划基线：Zircon `fix/npc-dialog-layout-20261202`，计划时源码 SHA `365f566a083d838e92d5d25c18e208faa699f4bc`。
- 隔离环境：Linux、Xvfb :100、Godot PC 800×600；本机未安装 Openbox/twm/fluxbox/xfwm4，因此不启动窗口管理器，直接用 xdotool 定向操作 Godot 窗口。清空 `WAYLAND_DISPLAY` 并传 `--display-driver x11` 强制 X11。中文、英文分别使用独立临时目录中的 ServerCore、只读 System.db 和新建 Users.db；ServerCore 只绑定 127.0.0.1 的专用端口。客户端使用全新 XDG 根目录和同一 System.db 校验和副本；`Debug/Client` 仅只读提供地图/声音资源，确保可见实际游戏场景。不得连接现有 Debug/ServerCore、远端服或调用 `login_game.sh all`。
- ServerCore runtime：将构建产物复制到每轮临时服务端根目录，使 `AppDomain.BaseDirectory`、`Server.ini`、`Database` 和 `Map` 指向同一隔离根；服务端日志留在临时目录并在结束后删除。
- 日志处理：Godot 使用临时 XDG 根下的普通日志文件，测试后删除；不得把 `--log-file` 指向 `/dev/null` 或其它特殊设备。
- 账号与外部服务：每轮通过 loopback 注册仅用于本次的合成账号/角色（客户端 GUI 注册或自动注册）；凭据随机生成，Shell 不回显，客户端日志只存入权限受限的临时 XDG 根并在测试后删除，不写入仓库或公开报告。邮件只在游戏服务器内部处理，不附加物品、不扣金币、不调用 SMTP。

| 用例 | 操作步骤 | 预期结果 | 证据 |
|---|---|---|---|
| MAIL-NOTFOUND-ZH-01 | 中文客户端登录临时服，进入游戏，打开通信窗的写邮件页；发送到 `NoSuchMailPeer`，金币 0、附件为空。 | 客户端显示“`NoSuchMailPeer`不存在”；表单不含私人数据，无 MailInfo 或附件变更。 | 800×600 客户端截图、临时库只读回读。 |
| MAIL-NOTFOUND-EN-01 | 英文客户端在另一套临时 Users.db/ServerCore 中执行同一请求。 | 显示“`NoSuchMailPeer` does not exist.”；无 MailInfo 或附件变更。 | 800×600 英文截图、临时库只读回读。 |
| MAIL-SAFEZONE-01 | 静态核查客户端附件入口及服务端防护。 | 由于客户端在安全区外拒绝放入背包附件，真实 UI 不可达；用例记 `SKIPPED`，不伪造包。 | `CommunicationDialog.TryRouteItem()` 与 `PlayerObject.MailSend()` 代码证据。 |
| MAIL-ISOLATION-01 | 启动后核对每轮 ServerCore cwd、监听地址和实际数据库文件；停服后检查副本并清理。 | 两轮服务仅监听 127.0.0.1；写入限于各自新建的临时 Users.db；原有服务/数据库未触碰。 | 本机进程、socket、文件打开与清理记录；公开报告不含路径、PID、端口或原始日志。 |

PASS 要求真实客户端请求收到中英文服务端拒绝文本，且请求未创建邮件记录。安全区附件分支因客户端不可达而明确跳过。截图不得包含登录字段、账号凭据、真实个人资料或私人聊天。