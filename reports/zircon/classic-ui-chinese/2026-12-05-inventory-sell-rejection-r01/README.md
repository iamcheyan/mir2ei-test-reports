# 普通玩家背包出售拒绝提示：实屏结果 r01（PASS，本地拒绝）

## 结论

经典 `InventoryDialog` 出售模式对不可售物品显示了中文拒绝提示：**“无法出售 平民布衣（男），它不能被出售。”** 客户端未将物品加入待售列表；没有点击“出售”，没有完成交易。此结果验证本地拒绝与中文消息，不代表自然掉落出售闭环通过；自然掉落出售仍 **BLOCKED**。

## 执行与核验

- 使用普通账号 `Sale9Probe`（`Admin=False`）连接临时 loopback ServerCore `127.0.0.1:27109`。ServerCore cwd `/tmp/zircon-sale9.m0CZ2J/server/app`，只监听 `27109/27110`；`System.db` 为只读副本。
- 停服前置审计：角色 slot 2 为 `Commoner Outfit (M)`，flags `Bound, Worthless`，`CanSell=True`；NPC #19 怡美接受 `Armour/Helmet`。悬停后看到中文物品名“平民布衣（男）”。
- 进入 NPC #19 `[变卖]` 模式后，左键未选择物品；按经典背包路径右键该物品格，出现完整拒绝句。`InventoryDialog.TrySelectForSale` 的 `Worthless` 分支调用 `Lang.UnableToSellHereCannotSold` 并在待售选择/发送前返回。未点“出售”。日志没有客户端出售请求或服务端出售处理事件。
- 停服 MirDB 仍为 1 account、1 character、3 UserItem、5 UserCurrency、0 MailInfo、Gold 0；slot 2 仍是同一件 `Bound|Worthless` 护甲。

## 截图

- [不可售护甲的中文拒绝提示](screenshots/INVENTORY-cannot-sell-bound-item-800x600.png)

验证计划：[inventory-non-sellable-rejection.md](../../../plans/zircon/inventory-non-sellable-rejection.md)。截图不含凭据或邮箱；没有提交出售。
