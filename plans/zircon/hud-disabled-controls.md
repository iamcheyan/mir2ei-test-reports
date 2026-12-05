# 经典 PC HUD disabled 入口：实屏验证计划

- 目标：核对经典 800×600 HUD 中受编译期开关控制的商城、寄售、副本、伙伴入口。观察中文可见状态、点击后的实际窗口/提示，以及是否产生购买、寄售、外部请求或角色数据变化；本轮只验证入口，不进行交易。
- 环境：临时 worktree、临时 ServerCore 输出根、只读 `System.db` 副本、临时 `Users.db`；服务端仅绑定 `127.0.0.1`。使用 GUI 普通账号/角色 `Sale9Probe`，确认 `Admin=False`。不使用 GM、购买、交易、发邮件、SMTP、附件或外部服务。
- 静态预期：`GameStoreEnabled`、`ConsignmentEnabled`、`DungeonEnabled`、`CompanionEnabled` 均为编译期 `false`。经典 HUD 的商城按钮可见性与 `LegacyHud` 做逻辑或，点击可能走角色窗回调；寄售/商城打开方法在 disabled 时直接返回；副本入口受 `DungeonEnabled` 条件控制；伙伴模式标签应隐藏。按实际 UI 结果记录，不把源码预期当成实屏结论。
- 执行：登录并通过启动公告后，逐个点击可见相关入口；每次前后截图，检查窗口、状态文字、服务端连接日志。停服后比较 `Accounts/Characters/UserItems/Currencies/MailInfo`，任何非预期变化都记录并停止进一步交互。
- 判定：按钮只打开预期的本地窗、显示中文且无 Hangul/英文残留；disabled 分支没有发出购买/寄售/外部请求、没有写入角色数据。未命中的控件或无法确认的点击一律记 BLOCKED，不推断成通过。
