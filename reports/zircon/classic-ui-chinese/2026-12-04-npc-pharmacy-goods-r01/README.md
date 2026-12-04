# Zircon PC 经典药房商品面板中英文审计

- 执行日期与时区：2026-12-04，JST。
- 客户端源码：[`348d7ef221d5ff7f2567f8254b0cb259f45008f8`](https://github.com/iamcheyan/Zircon-Godot/commit/348d7ef221d5ff7f2567f8254b0cb259f45008f8)，增加只读药房页面/商品面板审计入口；NPC 购买逻辑未改。
- 计划：[药房商品面板验收计划](../../../../plans/zircon/npc-pharmacy-goods-ui.md)，计划提交 `84892b15611b075eaa915f271d8114efe44deb58`。
- 平台与模式：Linux、Godot 4.6.3、.NET 10；PC 800×600、`UITestScene` 离线预览；不登录、不提供服务器或账号参数。
- 隔离数据：中文、英文各用全新临时 XDG 根目录和只读 `System.db` 副本，并设置独立 `MIR3_EI_ROOT`。源库与两份副本 SHA-256 均为 `511595c3f5709d21f6d771641ce3b5730a556da2e0b1cccfe05ca07b26dda865`；Data 目录权限 `0555`，数据库文件权限 `0444`；测试目录无 `Users.db`。Godot/Xvfb 已停止，临时目录已清理。

## 用例结果

| 用例 | 实际 | 状态 | 证据 |
|---|---|---|---|
| NPC-PHARMACY-DATA-01 | NPC #214“医神”入口页为 37331。离线扫描 EntryPage 的 SuccessPage、Button DestinationPage 和 Check FailPage 边后到达 8 个页面；其中 2 个 `BuySell`，1 个带有效商品，商品页为 37332，共 13 条、无缺失 Item 引用。扫描到的页面 `Say/Description` 中没有字面“购买药品”。 | PASS（数据清点） | 中英文计数一致；具体商品见两张截图。 |
| NPC-PHARMACY-ZH-01 | 用 System.db 页面 37332 的真实 Goods 直接预览 F1000/NPCGoodsPanel。13 件商品中首屏 5 行显示为“金创药（小）80、魔法药（小）84、金创药（中）200、魔法药（中）210、金创药（大）500”；名称、价格与数据断言匹配，面板布局通过。 | PASS（直接面板预览） | [中文商品面板](screenshots/npc-pharmacy-goods-cn-800x600.png) |
| NPC-PHARMACY-EN-01 | 同一 5 行按原文显示为 `Healing Potion` 80、`Mana Potion` 84、`Healing Potion (II)` 200、`Mana Potion (II)` 210、`Healing Potion (III)` 500；名称逐字回退、价格一致，布局通过。 | PASS（直接面板预览） | [英文商品面板](screenshots/npc-pharmacy-goods-en-800x600.png) |
| NPC-PHARMACY-NOOP-01 | 没有选择商品或触发购买；审计命令未启动或连接 ServerCore，也没有账号参数。源库与副本哈希一致；测试目录无 Users.db。 | PASS | 哈希、权限和进程停止摘要见上。 |
| 构建 | `dotnet build GodotClient/ZirconClient.csproj` 成功，0 errors、6 warnings。 | PASS | 构建输出留在执行端。 |

## 可达性边界

两种语言的实际商品文字与价格均通过离线面板预览。该预览直接将 System.db 页 37332 的 `NPCPage.Goods` 交给 NPCGoodsPanel，未执行服务器 NPCButton 跳转，因此不能声称已复现“购买药品”菜单的点击路径。页面图中存在一条含 13 件商品的 BuySell 定义，但静态文本扫描没有找到“购买药品”字样；先前实机菜单点击未进入面板的原因仍未由本次审计确认。滚动区总商品数为 13，本次只核对首屏 5 行；没有选择、购买或检查其余滚动行。

截图只展示普通药品及价格，不含凭据、聊天或个人资料。PNG 仅有 IHDR、sRGB、IDAT、IEND 块，没有文本元数据。