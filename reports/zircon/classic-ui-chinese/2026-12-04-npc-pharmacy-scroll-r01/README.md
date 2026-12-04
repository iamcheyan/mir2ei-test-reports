# Zircon PC 经典药房商品列表全表滚动复核

- 执行日期与时区：2026-12-04，JST。
- 客户端源码：[`e06e3b74c03b9b8f59fdde99d868cd4a58669eeb`](https://github.com/iamcheyan/Zircon-Godot/commit/e06e3b74c03b9b8f59fdde99d868cd4a58669eeb)，扩展离线审计以实际 DXVScrollBar 起点遍历完整列表；NPC 购买逻辑未改。
- 计划：[药房商品滚动验收计划](../../../../plans/zircon/npc-pharmacy-goods-scroll.md)，计划提交 `dfbcd5632914a395271b89ccb80db927f86026d4`。
- 平台与模式：Linux、Godot 4.6.3、.NET 10；PC 800×600、`UITestScene` 离线审计；不登录、不提供服务器或账号参数。
- 隔离数据：中文、英文各用全新临时 XDG 根目录和只读 System.db 副本，并设置独立 `MIR3_EI_ROOT`。源库与副本 SHA-256 均为 `511595c3f5709d21f6d771641ce3b5730a556da2e0b1cccfe05ca07b26dda865`；Data 目录权限 `0555`，数据库文件权限 `0444`；测试目录无 `Users.db`。Godot/Xvfb 停止，临时目录已清理。

## 结果

页面 37332 的 Goods 共 13 条、均有关联 Item。审计通过 NPCGoodsPanel 自己的滚动条依次设置 0、5、8；三个视口为 0–4、5–9、8–12，合计覆盖全部 13 条。每次滚动均等待 DXVScrollBar.ValueChanged 重建商品行，并逐行断言实际标签与 `Item.Local()`/`NPCGood.CostFor(currency, 1)` 一致。未选择商品或触发购买。

| 中文显示 | EnglishMessages/数据库原文 | 价格 |
|---|---|---:|
| 金创药（小） | Healing Potion | 80 |
| 魔法药（小） | Mana Potion | 84 |
| 金创药（中） | Healing Potion (II) | 200 |
| 魔法药（中） | Mana Potion (II) | 210 |
| 金创药（大） | Healing Potion (III) | 500 |
| 魔法药（大） | Mana Potion (III) | 525 |
| 太阳水 | Rejuvenation Potion | 500 |
| 万年雪霜 | Ginseng Of Eternity | 5,000 |
| 强效太阳水 | Rejuvenation Potion (II) | 3,000 |
| 蜡烛 | Candle | 10 |
| 火把 | Torch | 500 |
| 随机传送卷 | Scroll Of Random Teleport | 100 |
| 自由通行证 | Freedom Pass | 50 |

| 用例 | 实际 | 状态 | 证据 |
|---|---|---|---|
| PHARMACY-SCROLL-DATA-01 | 13/13 商品有有效 Item 引用；三个滚动起点覆盖全部行，名称和价格逐项匹配。 | PASS | 中英文 `UINpcPharmacyAudit` 日志摘要；上表为逐行值。 |
| PHARMACY-SCROLL-ZH-01 | 全部 13 个中文名称通过无遗留英文断言，价格匹配。最后一页 5 行完整可见。 | PASS | [中文末页](screenshots/npc-pharmacy-scroll-cn-bottom-800x600.png)；[首屏中文截图](https://github.com/iamcheyan/mir2ei-test-reports/blob/zircon-npc-pharmacy-goods-2026-12-04/reports/zircon/classic-ui-chinese/2026-12-04-npc-pharmacy-goods-r01/screenshots/npc-pharmacy-goods-cn-800x600.png)。 |
| PHARMACY-SCROLL-EN-01 | 全部 13 个物品名逐字回退 ItemInfo.ItemName，价格一致。最后一页 5 行完整可见。 | PASS | [英文末页](screenshots/npc-pharmacy-scroll-en-bottom-800x600.png)；[首屏英文截图](https://github.com/iamcheyan/mir2ei-test-reports/blob/zircon-npc-pharmacy-goods-2026-12-04/reports/zircon/classic-ui-chinese/2026-12-04-npc-pharmacy-goods-r01/screenshots/npc-pharmacy-goods-en-800x600.png)。 |
| PHARMACY-SCROLL-NOOP-01 | 只改变 UI 滚动位置；没有选择商品或调用 NPCBuy。System.db 哈希不变，测试目录无 Users.db。 | PASS | 副本权限/哈希及进程停止摘要见上。 |
| 构建 | `dotnet build GodotClient/ZirconClient.csproj` 成功，0 errors、6 warnings。 | PASS | 构建输出留在执行端。 |

## 可达性边界

本次验证的是当前 System.db 商品定义和 NPCGoodsPanel 的所有滚动视口。该离线预览不执行服务器 NPCButton 跳转，因此不验证“购买药品”菜单能否在游戏中打开页面；上一轮报告已明确保留此入口问题。购买按钮从未触发。

截图只展示普通游戏商品和价格，无凭据、聊天或个人资料。PNG 仅有 IHDR、sRGB、IDAT、IEND 块，没有文本元数据。