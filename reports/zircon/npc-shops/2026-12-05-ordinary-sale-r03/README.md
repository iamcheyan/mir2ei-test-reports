# 普通玩家 NPC 出售：实屏验证结果 r03（BLOCKED）

日期：2026-12-05  
结果：**BLOCKED**  
源码：`fix/npc-dialog-layout-20261202`，`0277c5992adc7a256c10e20b0f1c2277bc279a03`

## 交付判据（按本目标）

本项只有在“物品数量减少 + 金币增加”同时成立、并有服务端记录或隔离数据库复核时才算通过。**打开出售面板不算通过**，本轮也未打开面板，因此不构成任何部分通过。

## 隔离与可核验事实

- 临时 worktree、独立 ServerCore 输出根、只读 `System.db` 副本、独立 `Users.db`；服务端仅监听 `127.0.0.1:27085`（另有 user-count 端口 27086）。
- 启动后核对：PID 归属、`cwd=/tmp/zircon-sell.IGaY9T/server/app`、两个监听均为 loopback、数据库文件都在临时根内。
- 普通账号经客户端 GUI 注册、建角（`SellProbe`）；登录日志为 `[Account Logon] Admin: False`，全程未使用 GM 命令。
- 未执行购买、SMTP、外部请求或任何漏洞探测。

## 阻塞点（可复现）

1. **登录会把角色从写入位置挪走。** `PlayerObject.StartGame` 在 `Character.CurrentInstance == null` 分支里执行
   `Map map = SEnvir.GetMap(CurrentMap.Info.ReconnectMap); if (map != null && !InSafeZone) Teleport(map, map.GetRandomLocation());`。
   因此停服时用 `CharPosSetter` 精确写到 NPC 相邻格（例如 `(450,412)`、`(402,357)`）的角色，登录后会被传送到 `ReconnectMap` 的随机点；实测读回为 `(459,398)`、`(459,388)`、`(454,406)` 等，与写入值不一致。
2. **出生点到商店 NPC 之间有不可通过的地形。** 出生点 `(459,388)` 附近的 #20 金氏 `(446,405)`、#16 杂货商 `(450,413)` 都在视野内但隔着摊位/箱柜；从 `(450,400)` 向下走到 `(446,486)` 后，连续按住方向键 4.5–6 秒坐标完全不变（`(446,486)` 三次读数一致），说明该格向上被地形封锁，无法走到 NPC 相邻格。
3. **没有 GM/传送兜底可用。** 本项要求普通玩家账号，而 `@move` 需要 Admin；`--npc-audit` 家族依赖 `@move`，因此不能用于本用例。用伪造网络包或直接改 NPC 状态都不符合“正常游戏操作”约束。

## 已取得的证据

- 普通账号 `Admin: False` 的登录记录（服务端日志）。
- 隔离库售前基线：1 账号 / 1 角色 / 木剑×2、蜡烛×1、平民装×1 / 金币 0；`CanSell=True`、`Flags=None`，确认物品本身可售。
- 实屏截图：[Bichon 出生点世界态](screenshots/SALE-world-bichon-800x600.png)（出生点无相邻 NPC）。

## 结论

本轮**无出售证据**，按要求标记 BLOCKED。已查证跟进方向（只读副本 `audit/baseline`）：比奇城只有一条安全区 `SafeZoneInfo[29] "Bichon Central SafeZone Landing"`，`StartClass=Warrior`、`ValidBindPoints=0`（3 个点区域、无点列表），其范围**不包含** #20 金氏 `(446,405)`、#16 杂货商 `(450,413)`、#13 啊康 `(402,356)` 这些商店 NPC。因此两条可行路径是：为本用例角色设置落在目标 NPC 邻格的合法 `BindPoint`，或改到“商店 NPC 本身位于安全区内”的城镇；两者都必须在安全区内登录，才不会触发 `ReconnectMap` 随机传送。在此之前出售保持未验，不计入任何通过。
