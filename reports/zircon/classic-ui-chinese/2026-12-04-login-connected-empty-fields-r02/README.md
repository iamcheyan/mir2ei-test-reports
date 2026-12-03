# Zircon PC 经典登录页：连接状态空字段验证 r02

- 执行日期和时区：2026-12-04，JST（HX90）。
- 客户端与服务端源码 SHA：`b1303f2027824388e1f6dc1e94f27629553447ad`；Godot Client build 6 warnings / 0 errors，ServerCore build 0 warnings / 0 errors。
- 平台、版本、测试模式和数据类型：Linux、Godot 4.6.3 .NET、PC `--legacy-ui --lang CHINESE`、800×600、独立 Xvfb；新建临时 XDG 客户端配置目录；真实 ServerCore 仅监听 loopback 临时端口。本轮 `System.db` 为独立副本，ServerCore 在临时数据目录生成用户数据库文件。地图资源只读复用；注册、邮件、Web、支付和系统数据库同步均关闭。
- 前序结果：[r01 阻塞报告](../2026-12-04-login-connected-empty-fields-r01/README.md)，原因是登录场景含非空字段默认文本，未发送登录请求。
- 对应计划：[r02 复测计划](../../../../plans/zircon/pc-classic-login-connected-empty-fields-r02.md)。

| 用例 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|
| LOGIN-EMPTY-FRESH-01 | 以全新 XDG 配置启动中文经典登录页并等待 loopback 连接。 | 字段为空，显示账号/密码中文标签，登录按钮启用。 | 首屏两个字段为空，标签为“账号/密码”；客户端显示已连接服务端，登录按钮启用。 | PASS | [点击前登录页](screenshots/login-empty-connected-before-800x600.png) |
| LOGIN-CONNECT-EMPTY-02 | 正常点击“登录”一次，等待服务器返回。 | 空邮箱被拒绝；页面保留；按钮恢复。错误结果应能被中文用户读懂。 | 服务端按空邮箱返回 `BadEMail`；客户端留在登录页，按钮恢复，字段仍为空。失败前缀“登录失败”是中文，但动态枚举 `BadEMail` 仍显示英文。 | FAIL（中文可读性）；PASS（请求拒绝与页面恢复） | [拒绝结果页](screenshots/login-empty-connected-rejected-800x600.png) |
| LOGIN-CONNECT-EMPTY-DB-03 | 停服后核对进程、用户数据目录与客户端设置。 | 只访问临时数据；没有创建账号/角色；没有保存凭据。 | ServerCore cwd 和两个监听地址核对为临时目录与 `127.0.0.1`；strace 显示打开本轮 `System.db` 并初始化本轮 `Users.db`。服务端日志无账号登录、建号或角色创建事件。客户端设置 `RememberDetails=false`，保存邮箱与密码字段均为空。 | PASS | 本地进程、文件跟踪和配置检查；不公开日志、数据库或本机路径。 |

## 截图与隐私检查

两张 800×600 PNG 均逐张审核；账号和密码框内无字符或掩码内容，没有个人资料、外部聊天或内部主机地址。PNG 元数据已剥离，剥离前后解码像素 SHA-256 一致。报告不附原始日志、跟踪、数据库、配置或凭据。

## 结论与后续

空字段登录流程确实到达服务端并返回拒绝；按钮状态与页面停留符合预期。动态 `LoginResult` 枚举直接显示英文，导致错误提示不完全中文化。下一轮将只在中文模式本地化所有登录结果枚举，保持英文与日文映射不变，再用隔离 loopback 环境复测空邮箱错误。
