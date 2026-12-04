# 测试计划 · Zircon / PC 经典界面 / StartGame 欢迎提示

- 目标与范围：在真实经典 PC 客户端完成 `SelectScene → StartGame`，核对成功进入游戏时服务端 `Welcome` 公告是否按中文连接语言显示。预期文本：“欢迎来到传奇3，请开启你的游戏之旅吧！”
- 对应源码版本：客户端 `ca57a38275cf6b94bbdf1892ee10329b12abe2f9`；服务端 `442b1ee65011f996019d4bc31d09b41403c3951e`。
- 测试环境：Linux x64；Godot 4.6.3 PC 经典模式；X11/Xvfb，内部视口 800×600；一份只读 System.db 副本、一份全新临时 Users.db 的 loopback ServerCore；地图/客户端资源只读。仅使用 GUI 注册/登录，不传账号密码命令行参数。
- 测试数据：一次性合成账号和角色；不使用 GM 命令，不发送邮件，不提交任何游戏物品或货币操作。Godot 日志与 XDG 数据放权限受限临时目录，测试后删除。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| STARTGAME-WELCOME-ZH-01 | 登录临时 loopback 服务；创建一个合成角色；在选角页点“开始游戏”；等待成功过场后，在关闭公告前截取 800×600 客户端画面。 | `PlayerObject` 的 StartGame 成功路径发送 `Language.Welcome`；中文连接显示“欢迎来到传奇3，请开启你的游戏之旅吧！”，不出现英文 `Welcome to Zircon Server.` 或 Hangul。 | 可见欢迎提示、无凭据和角色名的截图；停服后清理临时 Users.db、日志与进程。 |
| STARTGAME-ISOLATION-01 | 启动后核对 cwd、监听地址与打开的数据库；停服后核对端口已释放。 | ServerCore 仅监听 127.0.0.1；读写只发生于本轮临时目录。 | 本机进程、socket、openat 数据库路径核验；公开报告不写入绝对路径、PID、端口或原始日志。 |

PASS 要求真实 StartGame 成功后屏幕显示预期中文欢迎文本；如果只到选角页或未出现公告，记录为 BLOCKED，不以源码静态结果替代实屏证据。