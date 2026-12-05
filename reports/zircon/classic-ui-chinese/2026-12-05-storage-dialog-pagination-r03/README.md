# 玩家仓库分页：实屏复测 r03（P01–P03 PASS）

## 结论

普通邮箱账号在 800×600 经典客户端打开 NPC #24 避难所杂货商的 F1001 仓库后，第一页显示 12 件物品；点击下一页后只显示第 13 件“黑色水晶戒指”，点击上一页恢复第一页 12 件。标题“仓库”可读，无可见 Hangul。停服前后 MirDB 物品槽位、货币和邮件计数一致，验收阶段没有存取、整理或交易。

## 隔离、fixture 与普通验收

- ServerCore 工作目录 `/tmp/zircon-storage-hitbox.Ebs9FM/server/app`，仅监听 `127.0.0.1:27109/27110`；`System.db` 是只读副本，`Users.db` 是临时副本。过程和窗口截图均不含凭据。
- 停服后以 `CharPosSetter` 将 `Sale9Probe` 放到当前 System.db 的 NPC #24 相邻格。`NPCFuncAudit` 目标清单只为本轮添加同图 SafeZoneInfo 坐标 `(408,116)`；fixture 阶段的临时 `MasterPassword` 仅保存在 0600 文件与 0600 临时 Server.ini 中。
- fixture 阶段通过 GUI 以角色名+临时主密码登录，使用 `@make` 创建 13 个 System.db 存在的不同物品，并通过 `DXItemCell` 的真实拿起/放下控件路径存入 F1001：Rejuvenation Potion、Scroll Of Random Teleport、Scroll Of Town Portal、Iron Bracer、Necklace Of Tranquility、Silver Bracelet、Gold Necklace、Horned Ring、Golden Bracelet、Magic Bracelet、Arisu Bracelet、Bracelet Of Exertion、Black Crystal Ring。角色在 `(392,117)` 时不在安全区；唯一 master  fixture 通过 `@move` 到经 System.db `SafeZoneInfo` 核验的 `(408,116)` 后完成移动。
- 停服读回后清空 MasterPassword 并重启。普通邮箱账号通过 GUI 登录，MirDB `Admin=False`。临时只读审计使用 NPC #24 的真实对象/链接事件打开 F1001，窗口可见后立即返回；该普通验收路径没有发送 `@move` 或 `ItemMove`。
- 页验收中点击下一页箭头中心约 `(151,175)`，再点击上一页约 `(42,175)`；最后 Escape 关闭。没有点击存取、整理、出售或购买控件。

## 数据基线与终态

fixture 后、页验收前后均为：1 account、1 character、15 UserItem、5 UserCurrency、0 MailInfo、Gold 0、`Admin=False`。Storage 槽 0–12 仍是上述 13 件 fixture；背包的 Wood Sword 与 Commoner Outfit (M) 槽位不变。三次 MirDB 查询也确认没有邮件或货币变化。

## 截图

- [第一页：12 件物品](screenshots/STORAGE-F1001-page-1-12-items-800x600.png)
- [第二页：第 13 件黑色水晶戒指](screenshots/STORAGE-F1001-page-2-item-13-800x600.png)
- [返回第一页：12 件物品](screenshots/STORAGE-F1001-page-1-return-800x600.png)

验证计划：[storage-dialog-pagination-localization.md](../../../../plans/zircon/storage-dialog-pagination-localization.md)。测试用的 NPC 审计 helper 只在隔离 worktree 临时扩展，未提交到生产分支；未伪造 `C.NPCButton`/`S.NPCStorage` 包或直接写仓库物品。
