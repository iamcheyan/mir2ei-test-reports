# Zircon PC 经典物品提示：ItemType 中文化 r01

- 执行日期和时区：2026-12-04，JST（HX90）。
- 客户端源码 SHA：`ef4824a11e5f621ae58c5bf64212faf02dbc073b`；GodotClient build 6 warnings / 0 errors。
- 平台、版本、测试模式和数据类型：Linux、Godot 4.6.3 .NET、`UITestScene --ui-audit --lang CHINESE`；Xvfb 根画布 1280×960。客户端只读载入游戏 `System.db` 物品定义，使用新的临时 XDG 配置目录；不启动 ServerCore、不登录账号、不打开用户数据库。
- 对应计划：[ItemType 中文化计划](../../../../plans/zircon/pc-classic-item-type-localization-r01.md)。

| 用例 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|
| TOOLTIP-TYPE-MAP-01 | 执行 `UIItemTooltipLocaleAudit`，遍历当前 `ItemType` 枚举。 | 38 个值在中文模式都有中文类别名；英语模式保留原始类别文本。 | `[UIItemTooltipLocaleAudit] PASS`；枚举中文映射和英文 `ToString()` 回退逐项通过。函数在非中文分支原样返回调用方文本，因此自定义 DescriptionAttribute 文本也不改动。Consumable 复用现有 `GameStoreDialogConsumablesLabel`，其余类型映射见下表。 | PASS | UI audit 运行输出保留在本地；不公开日志。 |
| TOOLTIP-TYPE-WEAPON-02 | 从真实 `System.db` 取 Weapon `ItemInfo`，构造临时内存 `ClientUserItem`，调用实际 tooltip builder 并在 DXLabel 预览。 | 提示显示中文 `类型: 武器`。 | `[UIItemTooltipPreview] PASS real System.db Weapon`；`[UIItemHoverAudit] PASS name/type/part/expiry/locked + per-line palette`。裁剪截图中的类别名完整可读。 | PASS | [Weapon tooltip 类型行](screenshots/item-tooltip-weapon-type-crop-640x300.png) |
| TOOLTIP-TYPE-ISOLATION-03 | 退出审计场景，检查临时数据与进程。 | 不创建服务器会话、账号或角色；不修改系统或用户数据库。 | 使用只读 `System.db` 物品定义；没有 ServerCore、账号登录或用户数据文件。日志、缓存和临时 XDG 配置均留在本轮临时目录。 | PASS | 本地进程与目录核验；不公开日志、数据库或本机路径。 |

## 中文 ItemType 映射

| `ItemType` | 中文界面文案 | `ItemType` | 中文界面文案 |
|---|---|---|---|
| `Nothing` | 无类别 | `Consumable` | 消耗品 |
| `Weapon` | 武器 | `Armour` | 防具 |
| `Torch` | 火把 | `Helmet` | 头盔 |
| `Necklace` | 项链 | `Bracelet` | 手镯 |
| `Ring` | 戒指 | `Shoes` | 鞋子 |
| `Poison` | 毒药 | `Amulet` | 护身符 |
| `Meat` | 肉类 | `Ore` | 矿石 |
| `Book` | 技能书 | `Scroll` | 卷轴 |
| `DarkStone` | 黑铁矿石 | `RefineSpecial` | 精炼特殊材料 |
| `HorseArmour` | 马具 | `Flower` | 花卉 |
| `CompanionFood` | 宠物食物 | `CompanionBag` | 宠物背包 |
| `CompanionHead` | 宠物头饰 | `CompanionBack` | 宠物背饰 |
| `System` | 系统物品 | `ItemPart` | 物品部件 |
| `Emblem` | 徽章 | `Shield` | 盾牌 |
| `Costume` | 时装 | `Hook` | 鱼钩 |
| `Float` | 浮漂 | `Bait` | 鱼饵 |
| `Finder` | 探测器 | `Reel` | 渔轮 |
| `Currency` | 货币 | `Bundle` | 礼包 |
| `LootBox` | 宝箱 | `SocketGem` | 镶嵌宝石 |

## 截图与隐私检查

公开图由 1280×960 UITestScene 捕获裁剪而来，PNG 元数据已剥离；裁剪后的解码像素 SHA-256 与原图对应区域一致。图片逐张审核，没有账号凭据、个人资料或连接信息。原始截图、运行日志及 System.db 均未公开。

## 范围限制

本轮在运行时审计全部 38 个枚举映射，并以真实 Weapon ItemInfo 验证实际 tooltip builder 与 DXLabel 预览；未在游戏库存中逐类打开所有 ItemType。训练经验、精炼/升级、复活、宝石类型等动态 tooltip 行不属于本轮，继续列入后续覆盖。