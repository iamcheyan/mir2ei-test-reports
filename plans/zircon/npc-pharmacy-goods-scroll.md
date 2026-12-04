# 测试计划 · Zircon / PC 经典界面 / 药房商品列表滚动

- 目标与范围：在上一轮确定的 NPC #214 医神 BuySell 页（System.db page 37332）上，滚动 `NPCGoodsPanel` 的其余 13 条真实药品，验证所有名称与 `NPCGood.CostFor` 价格在中文和英文配置下的显示。
- 数据边界：继续使用当前 System.db 中真实 NPCPage.Goods、ItemInfo 与 CurrencyInfo；不增加商品、不改数据库、不触发购买。中文使用 `Item.Local()`；英文逐字回退 `ItemInfo.ItemName`。
- 源码分支与计划基线：Zircon `fix/npc-dialog-layout-20261202`，计划时源码 SHA `348d7ef221d5ff7f2567f8254b0cb259f45008f8`。
- 测试环境与操作：Linux、Godot PC 800×600、`UITestScene` 离线审计；中文、英文分别使用全新临时 XDG 根目录和只读 System.db 副本，设置 `MIR3_EI_ROOT`。不启动 ServerCore、不登录、不连接服务端；不使用 `Users.db`。
- 滚动方式：对真实 DXVScrollBar 设置合法滚动值 `0 / 5 / 8`（13 件商品、5 行视口、最大起点 8），等待 `ValueChanged` 重建真实商品行；不调用购买回调。

| 用例 | 操作步骤 | 预期结果 | 证据 |
|---|---|---|---|
| PHARMACY-SCROLL-DATA-01 | 加载当前 page 37332 的 13 条 Goods，逐条核对名称、货币及 CostFor 价格。 | 13 条定义均有有效 Item；中文名无遗留英文，英文名逐字等于数据库原文；价格格式与面板相同。 | 中英文断言计数和 System.db 副本 SHA-256。 |
| PHARMACY-SCROLL-ZH-01 | 中文态依次将真实滚动条设为 0、5、8，遍历每个可见行。 | 三个视口合计覆盖全部 13 条，名称/价格行顺序匹配数据；首末页 800×600 无裁切。 | 中文末页截图；首屏见上一轮药房面板报告。 |
| PHARMACY-SCROLL-EN-01 | 英文态以同一数据和滚动位置复核。 | 全部 13 个 ItemName 原文回退、价格一致；首末页布局相同。 | 英文末页截图与逐项断言。 |
| PHARMACY-SCROLL-NOOP-01 | 退出两种语言态并清理临时根目录。 | 只改变 UI 滚动位置；不选择商品、不触发 NPCBuy；哈希不变，Godot/Xvfb 停止。 | 进程停止记录、权限和哈希摘要。 |

PASS 要求全部 13 条在三个真实滚动位置均可见且名称、价格断言通过；不将前一轮五行首屏结果扩写成全表覆盖。截图不得含凭据、聊天或个人资料。