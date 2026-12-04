# 交易物品报价与取消：实屏验证结果 r01

日期：2026-12-04  
结果：**BLOCKED（T01 PASS；T02 被测试数据阻塞；T03 未执行）**  
计划：[交易物品报价与取消计划](../../../../plans/zircon/trade-item-offer-cancel-localization.md)  
源码：`fix/npc-dialog-layout-20261202`，运行时代码 `6d79375bcc378baf3bb22a8c75fd56e0750701c5`；覆盖台账文档提交 `36e35a71560dddaf84d641e00c458d94326e5074`。

## 隔离与安全

- 临时 worktree、ServerCore 输出根和 `Users.db`；客户端与服务端使用同一只读 `System.db` 副本，服务端仅绑定 loopback。
- 两个普通账号和角色通过客户端 GUI 注册、创建；TradeTwo 用玩家命令开启接收交易。本轮不使用 GM、管理员命令、购买、伪造包或外部服务。
- 没有把物品报价或金币输入提交给服务器，也没有点击“确认交易”。双方打开空交易窗后以 Escape 关闭。

## 结果

**T01 PASS。** TradeOne 从经典 HUD 交易入口发出请求；TradeTwo 收到“TradeOne 请求交易”及“接受/拒绝”控件并接受。双方实际打开 TradeDialog，显示中文交易栏位、金币 0 和确认控件；两个物品格均为空。实屏证据：

- [TradeTwo 收到请求](screenshots/TRADE-request-dialog-TradeTwo-800x600.svg)
- [TradeOne 空交易窗](screenshots/TRADE-empty-dialog-TradeOne-800x600.svg)
- [TradeTwo 空交易窗](screenshots/TRADE-empty-dialog-TradeTwo-800x600.svg)

**T02 BLOCKED。** 停服后把临时 `Users.db` 复制到只读审计副本，再以 MirDB 读取：共 2 个账号、2 个角色、6 个 `UserItem`；每个角色有 3 件初始物品，金币为 0，邮件为 0。6 件物品均为 `Bound=true`。虽然物品定义允许交易，服务端 `PlayerObject.TradeAddItem()` 会拒绝绑定物品；计划不允许用 GM 发放物品，因此没有合格物品可报价，未发送 `TradeAddItem`。

**T03 未执行。** 因 T02 无法进入物品报价状态，没有可验证的报价取消回滚。双方空窗已用 Escape 关闭；本轮没有物品报价、金币报价或交易确认。

## 数据终态

停服后从临时 `Users.db` 创建只读审计副本；读回为账号 2、角色 2、物品实例 6、金币 0、邮件 0。该快照对应“请求已接受、空交易窗已关闭、未报价”的状态；本报告不把被绑定的初始物品计作可交易报价。
