# 普通玩家怪物掉落后出售：实屏验证计划

- 目标：完成用户优先项的真实交易闭环。普通玩家用角色自带武器击杀低阶怪，拾取一件服务端标记为可售且非 `Bound/Worthless` 的消耗品，卖给商店 NPC；必须看到数量减少与金币增加，并用停服前后 MirDB 对照。只打开出售面板不算通过。
- 源码：分支 `fix/npc-dialog-layout-20261202`，出售拒绝文案本地化修复 `6c2d5157`（当前覆盖台账为其后续 HEAD）。
- 环境：新的临时 worktree、临时 ServerCore 输出根、只读 `System.db` 副本、临时 `Users.db`；服务端仅绑定 loopback。临时 `Server.ini` 设置 `DistributeOrdinaryRespawns=False`，使普通 Chicken/Pig 使用数据库 `RespawnInfo.Region` 自然刷点；默认分布生成会把普通怪物放到全图合格格，低数量怪群在局部视野里难以定位（依据 `ServerLibrary/Models/Map.cs:434-439` 与 `DistributedRespawnMap.TrySpawn`）。除此以外使用正常服务器规则。一个 GUI 注册的普通账号/角色，`Admin=False`；登录凭据只放 0600 临时文件并从 GUI 输入。不使用 GM、`@make`、伪造包、购买、SMTP、附件或外部服务。
- 位置 fixture：角色用 `CharPosSetter` 在停服时放到比奇城安全格 `(456,400)`，登录后不触发 `ReconnectMap` 传送；随后用普通方向键/左键 `MouseWalker` 走向 Bichon Town map1/file `0` 的 Chicken/Pig 刷区。Chicken 区 RespawnInfo count=10、delay=10，数据点包括 `(400,402)` 周围；Pig 也有自然刷区。首次刷出窗口约 5–15 分钟；先让地图在线完整等过该窗口再判定无自然怪。NPC #16 杂货商位于 `(450,413)`，服务端接受 `Consumable`/`Torch`。
- 执行：在可攻击的自然 Chicken 或 Pig 相邻格普通攻击；若未掉出可售消耗品，最多再击杀 10 只。走到掉落格或相邻格（服务端 `PickUpRadius=1`），用游戏内左键点击地面物拾取。`Tab` 在当前 LegacyUi 的 `GameScene._Input` 中先切换 BigMap（`GameScene.cs:12223-12245`），会遮蔽 `KeyBindAction.ItemPickUp`，因此不得把 Tab 按键本身当成拾取证据。通过停服后的临时库确认新物品名称、数量、`CanSell=True` 且无 `Bound/Worthless` 后，保存售前数据库副本。重启同一隔离服、普通 GUI 登录；打开 #16 NPC 出售页，选中该物品并出售 1 件。
- 判定：实屏必须显示出售成功文案；售后停服 MirDB 复核同一 `UserItem` 数量减少 1、`UserCurrency.Amount`（Gold）增加与 NPC 回购价一致。服务端 `MilestoneType.CurrencyGain` 记录只作辅助证据，不假设它是 `CurrencyInfo` 的持久属性。缺少数量或金币差分就记 BLOCKED。

| 阶段 | 证据 |
|---|---|
| 获取 | 怪物死亡/拾取提示；售前背包截图；停服 MirDB：该 `UserItem` 的 Info、Count、Flags、CanSell、Gold |
| 出售 | NPC 出售模式与成功提示截图 |
| 复核 | 售前/售后 UserItem、UserCurrency.Amount、出售成功聊天/`CurrencyGain` 记录（若存在） |
