# 玩家仓库入口复测 r02：F1001 只读打开成功

## 结论

使用普通账号 `Sale9Probe`（`Admin=False`）通过 NPC #24 避难所杂货商的正常链接，已收到客户端 `S.NPCStorage` 并打开 F1001 `StorageDialog`。本轮只打开空仓库，没有存取物品；测试库前后仍为 3 件初始物品、金币 0。分页 P01/P02 仍 **BLOCKED**：当前仓库为空，尚未准备 13 件 fixture 物品。

## 执行与隔离

- ServerCore cwd `/tmp/zircon-storage-hitbox.Ebs9FM/server/app`，只监听 `127.0.0.1:27109/27110`；`System.db` 为只读副本，`Users.db` 为临时副本。
- `CharPosSetter` 停服时将普通角色放在 NPC #24 邻格；位置 `(MapIndex=5, 392,117)`，距 NPC `(394,116)` 两格。
- 第一次错误地把审计清单中的默认 Storage 项套到 #147，导致导航不匹配；随后使用只含 #24 的临时 manifest。客户端的临时只读审计路径通过 `ClickNpcAsync` 与 `ClickNpcLink` 走实际控件事件，提前退出于 `StorageDialog.Visible=true`，不执行 `ItemMove`。没有 GM 命令、购买、出售、邮件或附件操作。
- 客户端日志：NPC 对象 85（避难所杂货商），点击 ButtonID 1；客户端队列收到 `NPCStorage`；审计断言 F1001 可见。没有 `@move` 或聊天提交。
- 停服后 MirDB：1 account、1 character、3 UserItem、5 UserCurrency、0 MailInfo、Gold 0、`Admin=False`；三件初始 `Bound|Worthless` 物品未变。与打开前一致。

## 截图

- [F1001 空仓库已打开](screenshots/STORAGE-F1001-empty-open-800x600.png)：中文“仓库”窗体、空网格，无可见 Hangul；没有页码/分页箭头，因为本轮没有物品。

验证计划：[storage-dialog-pagination-localization.md](../../../../plans/zircon/storage-dialog-pagination-localization.md)。本结果只解除“NPC 入口未命中”的阻塞；仍需按计划在临时 fixture 阶段准备并存入 13 件物品，然后用普通账号验收第二页与停服基线。
