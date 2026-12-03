# Zircon 普通玩家出售木剑

- 记录于 2026-12-03 JST。历史实测归档。
- 测试基线 `95f8dbd0`，经典 PC 客户端，800×600，隔离服普通角色。
- 用例 `NPC-SALE-01`。与铁汉交谈，选择出售武器、选中一把木剑并确认出售。
- 预期是木剑数量减一，金币增加 25。客户端显示成交，测试数据库复核木剑 `1 → 0`，金币 `5,000 → 5,025`。成交 **PASS**。
- 首次打开面板时余额显示为 0，另列为待复测的界面问题。

## 实测证据

历史截图保留原始公开提交的固定链接。

- [选中木剑与报价](https://github.com/iamcheyan/Zircon-Godot/blob/8319f8fa635d2f167b4b101c98d0587ac535dbf4/screenshots/pc-classic-chinese-ui/NPC-sale-wood-sword-selected-800x600.png)
- [成交后的客户端画面](https://github.com/iamcheyan/Zircon-Godot/blob/8319f8fa635d2f167b4b101c98d0587ac535dbf4/screenshots/pc-classic-chinese-ui/NPC-sale-wood-sword-after-800x600.png)
- [源报告](https://github.com/iamcheyan/Zircon-Godot/blob/8319f8fa635d2f167b4b101c98d0587ac535dbf4/docs/PC_CLASSIC_CHINESE_UI_COVERAGE.md)
