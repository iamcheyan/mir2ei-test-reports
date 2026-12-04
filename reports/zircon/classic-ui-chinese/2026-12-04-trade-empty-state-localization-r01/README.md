# 双人交易请求与空交易窗实屏验收 r01

日期：2026-12-04  
结果：**PASS（T01、T02、T03）**  
源码：`fix/npc-dialog-layout-20261202`，`6d79375bcc378baf3bb22a8c75fd56e0750701c5`

## 隔离与操作

- 临时 worktree、临时 ServerCore 输出根、只读 `System.db` 副本与临时 `Users.db`；ServerCore 仅接受 loopback 连接。
- 两个普通账号均通过客户端 GUI 注册和登录；本次通过的交易流程未使用 GM 或管理员命令。截图中的 `TradeOne`、`TradeTwo` 是一次性测试角色别名。
- TradeTwo 通过玩家命令启用交易。TradeOne 当时的 `AllowTrade` 为 false；源码 `PlayerObject.TradeRequest()` 只检查接收方的 `Account.AllowTrade`，因此这符合服务端前置条件。
- TradeOne 点击经典 HUD 交易入口；TradeTwo 收到 `TradeOne 请求交易`，屏幕上的按钮为“接受”和“拒绝”。TradeTwo 接受后，两端均打开交易窗。未放入物品、未输入金币，也未点击“确认交易”；之后以 Escape 关闭双方窗口。

## 实屏结果

双方交易窗显示中文标题“物品交易”、双方栏位“用户”和“玩家”、金币栏及“确认交易”。两侧物品格均为空，双方金币均为 `0`。请求弹窗与接受后的双端画面见下方截图。

## 停服后的 MirDB 对照

将停服后的临时数据库副本与交易前备份分别以 MirDB 读取。账户、角色、物品、金币和邮件计数一致；交易没有转移物品或金币，也没有创建邮件。

| 指标 | 交易前备份 | 停服终态 |
|---|---:|---:|
| 账号数 | 2 | 2 |
| 角色数 | 2 | 2 |
| `UserItem` 实例总数 | 6 | 6 |
| 每个角色的物品实例 | 3 | 3 |
| 每个账号的金币 | 0 | 0 |
| 邮件数 | 0 | 0 |

`AllowTrade` 终态：TradeOne（请求方）为 false，TradeTwo（接收方）为 true；交易前备份相同。该差异也确认了接收方权限检查，不要求请求方启用交易。

## 截图

- [TradeTwo 收到请求](screenshots/TRADE-request-dialog-TradeTwo-800x600.svg)
- [TradeOne 的空交易窗](screenshots/TRADE-empty-dialog-TradeOne-800x600.svg)
- [TradeTwo 的空交易窗](screenshots/TRADE-empty-dialog-TradeTwo-800x600.svg)
