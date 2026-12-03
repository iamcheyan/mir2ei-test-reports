# Zircon PC 经典物品提示字段中文化复测

- 执行日期和时区：2026-12-03，JST（HX90）。
- 客户端与服务端源码 SHA：Godot 客户端 [`4f72438489`](https://github.com/iamcheyan/Zircon-Godot/commit/4f72438489b7fcaed698109233cb9501d4e8fbf1)；ServerCore NPC/道具逻辑未修改。
- 平台、版本、测试模式和数据类型：Linux、Godot 4.6.3、.NET 10；PC `--legacy-ui`、800×600；合成普通账号/TooltipAudit 角色；临时 loopback 测试服、System.db 副本与新建 Users.db。图片已裁剪，未包含账号凭据。
- 对应计划与前序记录：[物品提示复测计划](../../../../plans/zircon/item-tooltip-localization.md)；[此前固定标签覆盖报告](../2026-12-03-f700-f201-f950/README.md)（其结束时将 Health/Mana 记为未完成）。
- 本次结论：中文界面里生命、魔法、消耗品类型和冷却单位显示为中文；悬停未改变角色物品或金币。

| 用例 | 类型 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|---|
| TOOLTIP-ZH-01 | 实机 | 普通玩家打开背包，悬停同时有 Health/Mana 属性的万年雪霜。 | Health/Mana、Consumable、冷却时长均使用中文；数量和数值可读。 | 提示显示“类型: 消耗品 / 数量: 1/750 / 生命: +170 / 魔法: +250 / 冷却: 2秒 / 售价: 2,500”。 | PASS | [合成物品提示裁剪图](screenshots/synthetic-potion-tooltip-chinese.png) |
| TOOLTIP-EN-01 | 自动映射断言 | `UITestScene --ui-audit` 检查中文映射与非中文回退。 | 中文映射输出“生命/魔法/消耗品/2秒”；非中文映射保留 Health/Mana/Consumable/Seconds。 | `UIItemTooltipLocaleAudit` PASS；`UIItemHoverAudit` PASS。未启动英文界面做视觉检查。 | PASS（自动化映射） / SKIPPED（英文实屏） | 自动化输出未公开原始日志。 |
| TOOLTIP-NOOP-01 | 实机 + 隔离数据库 | 只悬停物品，退出并停止服务端后读回 Users.db 副本。 | 不消耗物品、不改变金币或权限。 | 读回 `Admin=False`、该物品数量 1、金币 1,000；与售前状态相同。 | PASS | 停服后隔离数据库只读摘要；数据库文件未公开。 |
| TOOLTIP-SETUP-01 | 环境重试 | 启动测试服并核对 Database 文件位置。 | ServerCore 从其独立工作目录中的 System.db/Users.db 副本加载。 | 首次启动因数据库副本只放在临时根、未放入服务配置使用的 Database 子目录而退出。修正临时布局后，`openat` 确认实际读取服务工作目录内两份副本，loopback 服务启动成功。 | FAIL → 重试 PASS | 本地进程/文件核对，不公开路径、PID、端口或原始日志。 |

## 截图和证据

发布前逐张检查裁剪图。画面只含合成物品提示；没有账号、角色选择页、密码、令牌、真实个人资料或聊天。原始数据库与日志留在本机并已清理；仅公开截图和脱敏结果。

## 问题、阻塞和复测

- 前序覆盖运行中观察到 `Health` / `Mana`、`Consumable` 和 `2 Seconds`；修复后本轮实机提示为中文。
- 英文配置的字符串回退通过自动化断言，但英文客户端视觉态未运行，明确标为 `SKIPPED`。
- 只覆盖已验证的 `Consumable` 名称、Health/Mana 字段和时间单位；其他 ItemType 名称、其他英文统计字段及全部道具提示组合仍待逐项盘点。
