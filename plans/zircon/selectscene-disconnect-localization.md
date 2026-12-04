# 测试计划 · Zircon / PC 经典界面 / 选角页断线提示

- 目标与范围：在经典 PC 选角页主动停止本轮临时 loopback ServerCore，验证客户端收到断线事件后显示中文提示“与服务器的连接被断开。”，并禁用角色操作。
- 对应源码版本：客户端 `ca57a38275cf6b94bbdf1892ee10329b12abe2f9`；服务端 `442b1ee65011f996019d4bc31d09b41403c3951e`。
- 测试环境：Linux x64；Godot 4.6.3 PC 经典模式；X11/Xvfb，800×600；只绑定 127.0.0.1 的独立 ServerCore；只读 System.db 副本和新建临时 Users.db；客户端 XDG 和 Godot 日志均使用权限受限临时目录。
- 测试数据：仅用 GUI 注册的合成账号；停在无角色选角页，不创建角色、不发送游戏操作、不使用 `--user`/`--pass` 参数。日志和数据库在结束后删除。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| SELECT-DISCONNECT-ZH-01 | GUI 注册并登录临时账号；确认选角页显示无角色；停止本轮 ServerCore；截取断线提示及选角控件状态。 | 显示 `与服务器的连接被断开。`；不出现英文残留，开始/创建/删除操作不可用。 | 800×600 客户端截图；静态文案来源 `LegacyEiText.ConnectionLost` 与 `SelectScene.ShowDisconnected()`。 |
| SELECT-DISCONNECT-ISOLATION-01 | 启动后核对 cwd、监听地址和实际打开的数据库；停服后确认端口释放。 | 服务只监听 loopback；写入限于临时 Users.db。 | 本机 openat/socket 记录；公开报告不含内部路径、端口、PID 或原始日志。 |

PASS 要求真实断开连接后看到预期中文提示；若提示未显示或选角控件仍可操作，记为 FAIL 并保留证据。