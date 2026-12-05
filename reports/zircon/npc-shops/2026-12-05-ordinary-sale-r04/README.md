# 普通玩家 NPC 出售：实屏验证结果 r04（BLOCKED，附 r03 订正）

日期：2026-12-05  
结果：**BLOCKED**（出售链路已跑通到出售模式；卡在“无合格可售物品”）  
源码：`fix/npc-dialog-layout-20261202`，`52f73808e17d1baff86e76b8d67b689442136ea2`

## 交付判据

本项只有在“物品数量减少 + 金币增加”同时成立、并有服务端记录或隔离数据库复核时才算通过。**打开出售面板不算通过**。本轮仍未达成，故仍为 BLOCKED。

## 对 r03 的两处订正

r03 的 BLOCKED 归因有错，已查实并订正：

1. **安全区子段用错字段。** 标记 `cell.SafeZone` 的是 `SafeZoneInfo.Region`（`SEnvir.CreateSafeZones` 中 `cell.SafeZone = info` 用的是 `info.Region.PointList`），而 `BindRegion` 只用于复活点。我此前按 `BindRegion` 判定，得出“安全区不含商店 NPC”的错误结论。
2. **按 `Region` 重新展开后结论相反。** 比奇城安全区 `Bichon Central SafeZone Area` **确实覆盖** #16 杂货商 `(450,413)` 及其相邻格 `(449,413)`/`(451,413)`。因此“普通账号走不到商店”不是障碍——本轮已实际走到并开启对话。

## 本轮实际跑通的链路（正常游戏操作）

| 步骤 | 结果 |
|---|---|
| 普通账号 GUI 注册、建角 `Sale4Probe` | 成功，`[Account Logon] Admin: False` |
| 停服写入 `(451,413)`（安全区内）后登录 | 位置保留，未被 `ReconnectMap` 传送 |
| 走到 #16 杂货商旁并点击 | 对话打开（`[NPCLegacy] call object=37`），选项为 购买物品 / 出售物品 / 询问有关商品的事 / 对今日的任务进行了解 / 结束 |
| 点击「**出售物品**」 | **成功**：`[NPCLegacy] button id=2`，背包切到出售模式，标题显示「变卖」，出现「出售」按钮 |
| 右键点蜡烛选中出售 | **被拒**：提示「无法出售 蜡烛，它不能被出售。」，总价仍为 0 |

## 阻塞点：新角色没有合格可售物品

停服后从隔离库读回该角色物品：

```
slot=0 Wood Sword            x1  flags=Bound, Worthless  canSell=True
slot=1 Candle                x1  flags=Bound, Worthless  canSell=True
slot=2 Commoner Outfit (M)   x1  flags=Bound, Worthless  canSell=True
```

三件初始物品**全部**带 `Worthless`。客户端（`InventoryDialog.TrySelectForSale` 的 `Worthless` 分支）与服务端（`PlayerObject.NPCSell` 的 `Worthless` 检查）都因此拒绝出售。

来源已定位：`PlayerObject.cs:1373` 在发放 `StartItem` 时固定写入 `UserItemFlags.Bound | UserItemFlags.Worthless`。这是刻意的防刷金设计，不是缺陷。

于是形成闭环：

- 该角色金币为 `0`，无法向任何 NPC 购买（杂货商最便宜的 `Scroll Of Random Teleport` 需 100 金币；药店 `Healing Potion` 需 80）。
- 新角色没有起始金币（`Config` 无该项，`AccountInfo` 建号也不发金）。
- 因此无法通过“买一个 Consumable 再卖回去”这类纯正常操作获得可售物品。

## 结论

出售的**界面与协议链路已经实测跑通**（菜单→出售模式→选中→拒绝提示），阻塞点从“到不了 NPC”精确收敛为“新角色没有非 `Worthless` 的可售物品”。

## 下一步的唯一纯正常游戏路径（已查证可行，未跑完）

不必动用 GM：**击杀低阶怪取掉落**即可获得非 `Worthless` 的可售物品。查 `System.db` 后确认比奇城（map 1）满足条件的掉落：

| 怪物 | 等级 / HP | 经 `MonsterInfo.Drops` 复核的可售掉落 | `DropInfo.Chance` |
|---|---|---|---|
| Chicken | lvl 5 / HP 7 | Chicken Blood（`Consumable`, `CanSell=True`）；Chicken Meat（`Meat`，杂货商不收） | Chicken Blood 10（约 1/10）；Meat 1、10 |
| Pig | lvl 6 / HP 15 | Healing Potion、Mana Potion、Rejuvenation Potion（均为 `Consumable`, `CanSell=True`）；Pork（`Meat`） | Potion 2 / 5（约 1/2、1/5）；Pork 1、10 |
| Deer | 未复核；本轮不依赖 | 未复核 | 未复核 |

- **更正：上一版把 Pig 的药水掉落错误归到 Chicken。** 临时只读 `System.db` 的 `MonsterInfo.Drops`：Chicken index 8 / AI 1 / HP 7 掉 Chicken Blood（`Consumable`, `CanSell=True`, Chance=10）和 Chicken Meat（`Meat`）；Pig index 9 / AI 2 / HP 15 才掉 Healing/Mana/Rejuvenation Potion（均可售，Chance=2 或 5）及普通装备。Pig 的药水适合 #16（`Consumable`/`Torch`）；掉出的 Armour/Helmet 可卖给 #19 怡美（服务端页面接受 `Armour`/`Helmet`）。临时服务端 `DistributeOrdinaryRespawns=False` 让这些普通怪按地图区域刷出；默认分布生成会把普通怪散到全图合格格。

第二轮改走 **按住左键连续寻路**（`MouseWalker`，比逐格按键可靠得多，实测 6 秒推进 10 格），从出生点 `(459,397)` 走到鸡群区 `(415,397)`，并从木桩/木桶旁多格点击尝试攻击。

**先前结论已订正**：我曾把客户端出现 3 次 `S.ItemsGained` 当成“击杀掉落已触发”。核对源码后该推断是错的——`ItemsGained` 只在 `PlayerObject.GainItem` 真正把物品放进背包时发出（`PlayerObject.cs:6495`），而登录时下发的初始物品同样走这条路径。连续两轮实验（sale6/sale8）在**停服后**读隔离 `Users.db`，背包始终只有初始 3 件 `Bound, Worthless`、金币 0，说明那 3 条 `ItemsGained` 是初始物品同步，**击杀掉落并未进入背包**。

- `PickUpRadius=1`（`PlayerObject.cs:2664`），物品须在同格/邻格。Tab 被 `GameScene._Input` 用于 BigMap；本地化/功能修复 `ce8f392e1e` 将默认 `KeyBindAction.ItemPickUp` 改为 `Shift+Tab`，保留普通 Tab 开关 BigMap。旧的 Tab 拾取尝试不构成证据。

### sale9 后续复测（隔离服 127.0.0.1:27109）

- 使用临时 worktree、临时 ServerCore 输出根、只读 `System.db` 副本与临时 `Users.db`；核对 ServerCore 工作目录为 `/tmp/zircon-sale9.m0CZ2J/server/app`，仅监听 `127.0.0.1:27109` / `27110`。`Sale9Probe` 经 GUI 注册，停服 MirDB 核对 `Admin=False`。
- 临时 `DistributeOrdinaryRespawns=False` 后客户端收到自然 Chicken/Pig 对象；普通客户端发出 `C.Attack`。Tab/BigMap 冲突修复后，Shift+Tab 不再打开 BigMap；未取得可核验的地面物拾取。
- 最后停服审计：`Sale9Probe` 仍只有 3 件初始 `Bound, Worthless` 物品，Gold `0`；没有新增 `UserItem`，没有出售数量或金币变化。因此普通玩家出售闭环仍 **BLOCKED**。
- 同一普通账号实开比奇 NPC #19 怡美的“出售防御工具”页：中文页标题“变卖”、按钮“卖出”、数量 0；仅浏览，未点击卖出。屏幕中的平民布衣是初始 `Bound|Worthless` 物品，不计作可售掉落。见[实屏截图](screenshots/NPC19-armor-sell-panel-800x600.png)。

- `dotnet build GodotClient/ZirconClient.csproj -c Debug`（修复 `ce8f392e1e` 后）成功，0 errors、6 warnings。

## 顺带修复的缺陷

- 诊断期间修复两处客户端问题：`6c2d5157` 本地化出售拒绝提示；`ce8f392e1e` 把普通物品拾取键改为 `Shift+Tab`，避免与 Tab BigMap 快捷键冲突。

## 环境

- 临时 worktree、独立 ServerCore 输出根、只读 `System.db` 副本、独立 `Users.db`；服务端仅监听 `127.0.0.1:27095`。
- 结束后临时进程与目录全部清理；未使用 GM 命令、未购买、未发 SMTP、未做外部探测。证据不含凭据。
