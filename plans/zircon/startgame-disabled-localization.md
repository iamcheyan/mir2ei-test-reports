# 测试计划 · Zircon / PC 经典界面 / StartGame 禁用提示

- 目标与范围：在经典 PC 选角页通过临时 ServerCore 配置 `AllowStartGame=False`，验证真实 StartGame 请求返回 `StartGameResult.Disabled` 后的中文错误提示。
- 对应源码版本：客户端 `ca57a38275cf6b94bbdf1892ee10329b12abe2f9`；服务端 `442b1ee65011f996019d4bc31d09b41403c3951e`。
- 测试环境：Linux x64；Godot 4.6.3 PC 经典模式；X11/Xvfb，800×600；临时 loopback ServerCore、只读 System.db 副本和新建可丢弃 Users.db；Web 关闭，邮件仅指向回环。客户端 XDG、日志和账号凭据均位于权限受限临时目录。
- 测试数据：通过 GUI 注册合成账号并创建一个角色；不传 `--user`/`--pass`，不使用 GM 命令，不进入游戏世界，不提交物品/货币操作。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| STARTGAME-DISABLED-ZH-01 | 登录临时服务，创建一个角色；点击选角页“开始游戏”，等待服务器拒绝回包。 | `StartGameResult.Disabled` 由经典 UI 显示 `无法开始游戏。`；选角界面保留，取消提示后可以继续操作。 | 800×600 客户端截图，显示中文拒绝文案且无凭据。 |
| STARTGAME-DISABLED-ISOLATION-01 | 核对服务端 cwd、监听地址、数据库打开路径；停服确认端口释放。 | ServerCore 仅监听 127.0.0.1；数据库写入仅限本轮临时根。 | 本机 openat/socket 核验；公开报告不包含绝对路径、PID、端口或原始日志。 |

PASS 要求客户端发出真实 StartGame 请求并收到 Disabled 结果后显示预期中文文案；若请求未发出或错误来自连接断开，记录为 BLOCKED，不以源码静态结果替代实屏证据。