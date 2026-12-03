# Zircon PC 经典物品提示 StatDescription 属性名复测 r01

- 日期：2026-12-04，JST。
- 客户端分支与 SHA：`fix/npc-dialog-layout-20261202`，`aceefe658cf97b9eca55e642b1d257342b870028`。
- 计划：[StatDescription 属性名 r01 测试计划](../../../../plans/zircon/pc-classic-tooltip-stat-names-r01.md)。
- 环境：Linux；Godot 4.6.3 .NET；`UITestScene --ui-audit --lang CHINESE`；Xvfb 桌面 1280×960，应用 viewport 800×600。全新临时 XDG 目录；客户端从只读临时 System.db 副本加载 500 个 ItemInfo。没有启动 ServerCore、登录或使用用户数据库。
- 构建：`dotnet build GodotClient/ZirconClient.csproj` — PASS，0 errors、6 warnings。

| 用例 | 操作与预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|
| TOOLTIP-STATS-CN-01 | 扫描普通物品与套装的可显示 Stat 行；检查属性标题、元素/法术分组、阈值后缀和复活冷却值均中文，数值格式不变。 | `UIItemTooltipStatAudit` PASS：54 个 Stat key，873 条物品行、51 条套装行；未映射集合为空。另有元素攻击/抗性/弱点、Spell Power、出售阈值、复活冷却专项断言 PASS。 | PASS | 客户端 audit 摘要；未公开原始日志。 |
| TOOLTIP-STATS-EN-02 | 对相同输出调用英语分支。 | 当前 54 个 Stat key 的 `Stats.GetDisplay` 输出逐字回退；SaleBonus、复活冷却、Recall 命令标识和元素分组专项回退 PASS。 | PASS | `UIItemTooltipStatAudit`。 |
| TOOLTIP-STATS-PREVIEW-03 | 使用真实 Weapon/Set ItemInfo 和内存 FireAttack Stat 生成属性预览。 | 装备“物理攻击: 2-5”、宝石示例“元素攻击: 火焰 +3”；套装显示“攻击速度: +3 / 元素攻击: 风 +4 / 暴击率: +4%”。文字完整可读，所有数值为正。 | PASS | [属性行预览截图](screenshots/tooltip-stat-preview.png)。 |
| TOOLTIP-STATS-ISOLATION-04 | 退出客户端并核对临时目录。 | System.db 文件权限 0444、目录权限 0555；目录只含该副本。客户端和 Xvfb 已退出，副本与客户端 System.db 内容一致；没有 ServerCore、登录会话或用户数据库。 | PASS | 本地文件权限与内容核对；不公开数据库或路径。 |

## 视觉与数据审查

逐项审阅了 PNG。装备、宝石示例和套装行均无裁切；没有账号、角色、凭据或个人资料。PNG 已去除嵌入元数据。

当前 System.db 没有任何 `ItemType.SocketGem` ItemInfo。首次 audit 因预期存在该记录而报 socket fixture `FAIL`、预览 `BLOCKED`；检查数据后修订了计划及 fixture，改用纯内存 `Stats` FireAttack 行验证同一共享 localizer。最终 audit 中 `gemStatFixture=PASS`。因此这张图证明 stat formatter 的宝石行可读性，不证明当前数据库存在可装备宝石定义。

通用 `--ui-audit` 另报 `UIItemGridAudit` FAIL（`badges=False`、`lootLock=False` 等）；它与 StatDescription 文案无关，本轮未修改。tooltip locale、Stat 行、状态和 Stat 预览 audit 均 PASS。

## 范围外待审

只覆盖当前 System.db 中实际出现的 54 个可见 Stat key。未在当前物品/套装定义中出现的 `StatDescription` enum 值、数据库 `ItemInfo.Description` 与 `SetInfo.SetName` 自由文本不在本轮范围。
