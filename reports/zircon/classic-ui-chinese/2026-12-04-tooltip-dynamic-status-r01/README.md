# Zircon PC 经典物品提示动态状态文案复测 r01

- 日期：2026-12-04，JST。
- 客户端分支与 SHA：`fix/npc-dialog-layout-20261202`，`a70f17a8fdb63344c41d8af9775bbefaff02eca1`。
- 计划：[动态状态文案 r01 测试计划](../../../../plans/zircon/pc-classic-tooltip-dynamic-status-r01.md)。
- 环境：Linux；Godot 4.6.3 .NET；`UITestScene --ui-audit --lang CHINESE`；Xvfb 桌面 1280×960，应用 viewport 800×600。全新临时 XDG 目录；`MIR3_EI_ROOT` 指向临时只读 System.db 副本。没有启动 ServerCore、登录或使用用户数据库。
- 构建：`dotnet build GodotClient/ZirconClient.csproj` — PASS，0 errors、6 warnings。

| 用例 | 类型 | 操作与预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|
| TOOLTIP-STATUS-CN-01 | UI audit | 检查复活、Gem Purity 五档、锁定提示、插槽、交易与绑定状态、书页和套装标题、未知需求的中文输出。 | `UIItemTooltipStatusAudit` PASS；Purity 五个区间均按预期输出中文。 | PASS | 客户端审计结果；未公开原始日志。 |
| TOOLTIP-STATUS-EN-02 | UI audit | 同一固定文案返回原文；检查碎片、性别、Max/Unknown 需求及复活状态回退。 | 固定文案、碎片、性别、需求和宝石纯度回退精确 PASS；复活倒计时精确输出 `Revival ready in 2 Seconds`。未运行英文界面实屏。 | PASS | `UIItemTooltipStatusAudit`。 |
| TOOLTIP-STATUS-PREVIEW-03 | 视觉审阅 | 渲染 formatter 生成的内存状态示例。 | 复活倒计时、Fragment II、纯度、交易限制、绑定、空插槽、性别、最高伙伴等级、4级书页限制及套装/部件/套装加成标题均完整可见。例值：2秒、数量2、最高伙伴等级5。 | PASS | [动态状态预览截图](screenshots/item-tooltip-status-preview.png)。 |
| TOOLTIP-STATUS-ISOLATION-04 | 隔离核验 | 退出进程并检查 System.db 副本和临时目录。 | System.db 位于临时根，文件权限 0444、目录权限 0555；目录只含该副本。客户端和 Xvfb 已退出。生产客户端 System.db 与测试前复制的副本内容一致；没有 ServerCore、登录会话或用户数据库。 | PASS | 本地文件权限与内容核对；不公开数据库或路径。 |

## 视觉与数据审查

逐项审阅了 PNG。例值均为正数，文字清晰、无裁切；没有账号、角色、凭据或个人资料。PNG 已去除嵌入元数据。画面只使用 System.db 中的物品定义和纯内存状态，不包含角色或用户资料。

首次启动探测发现 DatabaseLoader 优先使用 `MIR3_EI_ROOT`，没有指向临时目录；进程立即停止。之后将该变量显式指向临时 System.db 副本再运行。原始客户端 System.db 与测试副本内容一致；报告证据只来自最终隔离运行。

## 非本轮审计结果

通用 `--ui-audit` 同时输出 `UIItemGridAudit` FAIL（该项报告 `badges=False`、`lootLock=False` 等）。此项不属于 tooltip 文案范围，本轮未修改；tooltip locale、动态状态和预览三个相关 audit 均 PASS。

## 范围外待审

`StatDescription` 生成的属性名、镶嵌宝石属性行、套装加成属性名，以及数据库 `ItemInfo.Description` / `SetName` 数据仍可能含英文；本报告不覆盖这些内容。
