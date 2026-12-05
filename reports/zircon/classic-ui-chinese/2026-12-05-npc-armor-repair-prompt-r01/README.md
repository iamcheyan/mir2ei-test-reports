# NPC #19 怡美护甲修理：实屏结果 r01（仅确认提示）

## 结论

普通账号可以从怡美的“修理防御工具”链接进入中文确认提示 **“确实要修理吗?”**。该链接直接打开确认框，不显示费用或修理项目列表；本轮没有点确认，因此不证明修理功能完成，也没有修理角色物品。

## 执行与数据核验

- 使用 GUI 普通账号 `Sale9Probe`（`Admin=False`），连接临时 ServerCore `127.0.0.1:27109`；服务器工作目录 `/tmp/zircon-sale9.m0CZ2J/server/app`，仅监听 loopback `27109/27110`。`System.db` 为只读副本，`Users.db` 为隔离副本。
- 角色位于 `(477,407)`，与怡美 #19 相邻。通过 NPC 菜单“修理防御工具”锚点 `(179,156)` 打开确认提示；没有按确认或执行修理。
- 停服后 MirDB 仍为 1 account、1 character、3 UserItem、5 UserCurrency、0 MailInfo、Gold 0；`Admin=False`，三件初始 `Bound|Worthless` 物品数量不变，位置仍为 `(477,407)`。

## 截图

- [“确实要修理吗?”实屏提示](screenshots/NPC19-armor-repair-confirmation-800x600.png)

验证计划：[npc-armor-repair-panel.md](../../../plans/zircon/npc-armor-repair-panel.md)。截图不含凭据或邮箱；没有提交修理。
