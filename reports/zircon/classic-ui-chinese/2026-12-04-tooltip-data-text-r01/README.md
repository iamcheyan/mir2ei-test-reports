# Zircon PC 经典物品提示数据库文本复测 r01

- 日期：2026-12-04，JST。
- 客户端分支与 SHA：`fix/npc-dialog-layout-20261202`，`d6de652b5aec185ef4febf5ccf861f9957babf36`。
- 计划：[数据库描述与套装名称 r01 测试计划](../../../../plans/zircon/pc-classic-tooltip-data-text-r01.md)。
- 环境：Linux；Godot 4.6.3 .NET；分别以 `--lang CHINESE` 和 `--lang ENGLISH` 顺序运行 `UITestScene --ui-audit`；Xvfb 桌面 1280×960，应用 viewport 800×600。两轮使用独立临时 XDG 配置和只读临时 System.db 副本；没有启动 ServerCore、登录或使用用户数据库。
- 构建：`dotnet build GodotClient/ZirconClient.csproj` — PASS，0 errors、6 warnings。

| 用例 | 实际 | 状态 | 证据 |
|---|---|---|---|
| TOOLTIP-DATA-CN-01 | `[UIItemTooltipDataTextAudit] PASS lang=CHINESE sets=5 parts=16 descriptions=4`。五个 SetName 显示为“古王国/狂风/虹魔/记忆/魔血”；16 个套装部件名均通过现有 ItemInfo 名称映射。四条非空 ItemInfo.Description 保持原有中文。 | PASS | 中文 audit 摘要；预览见下图。 |
| TOOLTIP-DATA-EN-02 | `[UIItemTooltipDataTextAudit] PASS lang=ENGLISH sets=5 parts=16 descriptions=4`。套装名及部件名逐字回退到 System.db 英文原文；描述原文不变。 | PASS | 英语 audit 摘要；未公开原始日志。 |
| TOOLTIP-DATA-PREVIEW-03 | 真实 SetInfo 与 ItemInfo 显示“套装: 狂风”、部件“狂风戒指/狂风项链”和中文描述；同时显示物品、宝石示例和套装属性行。 | PASS | [套装名称与部件预览截图](screenshots/set-data-tooltip-preview.png)。 |
| TOOLTIP-DATA-ISOLATION-04 | 两个客户端顺序退出；System.db 仅从临时只读副本加载，文件 0444、目录 0555，副本与客户端 System.db 内容一致；无 ServerCore、登录或用户数据库。 | PASS | 本地文件权限与内容核对；不公开路径或数据库。 |

## 视觉审查

逐项审阅了 PNG。套装名、两个部件名、物品说明和五行属性完整可读，没有裁切；显示值均为正数；没有账号、角色、凭据或个人资料。PNG 已剥离嵌入元数据。

`ItemInfo.Description` 当前只有 4 个唯一非空值，均已是中文，因此本轮保留数据库文本，没有增加描述覆盖表。当前 System.db 没有 `ItemType.SocketGem` ItemInfo；预览中的“元素攻击: 火焰 +3”来自内存 `Stats` fixture，用于确认共享 stat localizer 的宝石行格式。

通用 `--ui-audit` 还输出 `UIItemGridAudit` FAIL（`badges=False`、`lootLock=False` 等），与本轮数据库文本无关，未修改。Tooltip locale、Stat、status 与 data-text audit 均 PASS。
