# 普通玩家选择不可出售物品：本地拒绝提示验证计划

- 目标：用普通账号在经典背包出售模式中选择初始 `Bound|Worthless` 护甲，实屏确认 `UnableToSellHereCannotSold` 显示中文；不执行出售。
- 前置：隔离 `Users.db` 审计确认 `Commoner Outfit (M)` 为初始 `Bound|Worthless`，普通账号 `Admin=False`；NPC #19 怡美接受 `Armour/Helmet`。`InventoryDialog.TrySelectForSale` 对 `Worthless` 在客户端显示拒绝提示并提前返回，出售按钮不触发。
- 环境：临时 worktree、临时 ServerCore 输出根、只读 `System.db` 副本、临时 `Users.db`；服务端仅绑定 `127.0.0.1`。凭据从 0600 临时文件读取，不记录、不截图。
- 执行：进入比奇，打开 NPC #19“出售防御工具”页，确认 `InventoryDialog` 进入 `[变卖]` 模式；悬停确认目标格为初始护甲后点击一次，记录本地拒绝提示。不得点击“卖出”，不得选其他物品。
- 验证：客户端无 `C.NPCSell`/出售请求；停服 MirDB 前后 `UserItems`、Gold、货币及邮件计数不变。若未看到拒绝提示或出现选择状态，立即停止并记 BLOCKED。
