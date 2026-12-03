# Zircon PC 经典登录页：登录结果码中文化 r03

- 执行日期和时区：2026-12-04，JST（HX90）。
- 客户端与服务端源码 SHA：客户端 `8b0214d8989e722977742ff657edddca6b69bd96`；ServerCore 从同一源码 HEAD 构建。GodotClient build 6 warnings / 0 errors；ServerCore build 0 warnings / 0 errors。
- 平台、版本、测试模式和数据类型：Linux、Godot 4.6.3 .NET、PC `--legacy-ui --lang CHINESE`、800×600、独立 Xvfb 和全新临时 XDG 配置。ServerCore 仅监听 loopback 临时端口，工作目录在本轮临时应用目录；strace 记录打开本轮 `Database/System.db`。ServerCore 未打开现有用户数据库，停止时临时 `Users.db` 不存在。
- 前序结果：[r02 报告](../2026-12-04-login-connected-empty-fields-r02/README.md) 记录了功能通过但 `BadEMail` 仍显示英文。
- 对应计划：[r03 登录结果码本地化计划](../../../../plans/zircon/pc-classic-login-result-localization-r03.md)。

| 用例 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|
| LOGIN-RESULT-CN-01 | 中文经典登录页连接隔离服，保持账号和密码为空并点击“登录”一次。 | 空邮箱由服务器拒绝；界面显示中文错误，不露出英文枚举；页面保留，按钮恢复。 | ServerCore 返回 `BadEMail`；界面显示“登录失败: 邮箱格式错误”，没有英文结果码；仍在登录页，按钮恢复，字段为空。 | PASS | [点击前登录页](screenshots/login-result-cn-before-800x600.png)；[中文拒绝结果](screenshots/login-result-cn-bad-email-800x600.png) |
| LOGIN-RESULT-LOCALES-02 | 静态核对 `LoginResult` 枚举和非中文回退。 | 当前全部枚举状态有中文映射；英文与日文保留原枚举标识。 | `ChineseMessages.FormatLoginResult` 覆盖全部 11 个枚举值；`StringMessages` 基类返回 `result.ToString()`，EnglishMessages 和 JapaneseMessages 均未重写，故英语/日语回退不变。 | PASS（静态） | 源码审阅；实际空邮箱回包由 LOGIN-RESULT-CN-01 验证。 |
| LOGIN-RESULT-ISOLATION-03 | 停服后核对数据库路径、客户端设置和服务进程。 | 只有临时数据访问；无账号/角色新增；客户端不持久化凭据。 | cwd 为本轮临时应用目录；两个监听地址均为 `127.0.0.1`；跟踪只显示本轮 `System.db`，未打开任何现有用户数据库，临时 `Users.db` 不存在。客户端 `RememberDetails=false`，保存邮箱/密码长度均为 0；服务端无账号登录、建号或角色创建事件。 | PASS | 本地进程、文件跟踪与客户端配置核验；不公开日志、数据库或本机路径。 |

## 当前枚举映射

| `LoginResult` | 中文界面文案 |
|---|---|
| `Disabled` | 服务器暂不允许登录 |
| `BadEMail` | 邮箱格式错误 |
| `BadPassword` | 密码格式错误 |
| `AccountNotExists` | 账号不存在 |
| `AccountNotActivated` | 账号尚未激活 |
| `WrongPassword` | 密码错误 |
| `Banned` | 账号已封禁 |
| `AlreadyLoggedIn` | 账号已在线 |
| `AlreadyLoggedInPassword` | 账号疑似异地登录，密码已重置 |
| `AlreadyLoggedInAdmin` | 账号正处于管理员登录状态 |
| `Success` | 登录成功 |

## 截图与隐私检查

两张 800×600 PNG 均单独审核；字段内没有字符或掩码，画面未显示账号、密码、个人资料或外部主机地址。图片元数据已剥离，剥离前后的解码像素 SHA-256 一致。原始日志、跟踪文件、客户端配置和数据库未发布。

## 结论

空字段连接流程完成端到端回归：ServerCore 拒绝空邮箱，中文结果文案可读，登录页和按钮状态正常。中文映射覆盖了当前全部 11 个 `LoginResult` 枚举值；英语与日语继续使用原枚举名称。