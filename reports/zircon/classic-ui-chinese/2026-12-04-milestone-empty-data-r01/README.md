# Zircon PC 经典里程碑文本空数据与标题回退审计

- 执行日期与时区：2026-12-04，JST。
- 客户端源码：[`269910d9d37eaadae5b16f0c308a8177c3341adc`](https://github.com/iamcheyan/Zircon-Godot/commit/269910d9d37eaadae5b16f0c308a8177c3341adc)。`MilestoneDialog` 窗口标题和无定义回退改用 `QuestDialogMilestonesTitleAchievedLabel`。
- 计划：[MilestoneDialog 文本验收计划](../../../../plans/zircon/milestone-ui-text-localization.md)，最终计划提交 `8b28aa8fe1db221661d47126882129f004d4c579`。
- 平台与模式：Linux、Godot 4.6.3、.NET 10；PC 800×600、`UITestScene` 离线运行；不登录，不提供服务器或账号参数。
- 隔离数据：中文、英文使用独立临时 XDG 根目录和只读 `System.db` 副本，并分别通过 `MIR3_EI_ROOT` 加载。源库与两份副本 SHA-256 均为 `511595c3f5709d21f6d771641ce3b5730a556da2e0b1cccfe05ca07b26dda865`；Data 目录权限 `0555`，数据库文件权限 `0444`；测试根目录无 `Users.db`。Godot/Xvfb 停止，临时目录已清理。

## 用例结果

| 用例 | 实际 | 状态 | 证据 |
|---|---|---|---|
| MILESTONE-DATA-01 | 中文和英文审计均读到 `MilestoneInfo=0`、关联任务 `0`、文本字段行 `0`、唯一文本 `0`、含英文文本 `0`。当前库没有里程碑标题、说明或任务正文可翻译。 | PASS（数据边界） | 中英文 `UIMilestoneTextAudit` 计数；副本哈希见上。 |
| MILESTONE-FIXED-01 | 未调用 `ShowMilestone`，只打开空窗口壳核对固定文案。中文标题“称号达成”、按钮“领取”；英文标题“Title Achieved”、按钮“Claim”。两种布局均在 800×600 内完整显示。 | PASS | [中文窗口壳](screenshots/milestone-shell-zh-800x600.png)；[英文窗口壳](screenshots/milestone-shell-en-800x600.png)。 |
| MILESTONE-ZH-01 | 当前 System.db 没有可传给 MilestoneDialog 的真实 MilestoneInfo；未构造虚构定义。 | SKIPPED（无定义） | 无动态内容截图。 |
| MILESTONE-EN-01 | 同一空库没有可验证的里程碑动态字段。 | SKIPPED（无定义） | 无动态内容截图。 |
| MILESTONE-UI-01 | `ApplyLegacyEiLayout()` 将里程碑 tab 控件透明化；`LegacyQuestTabOverlay` 只显示“当前任务/已完成任务”两个标签，经典 F700 没有可见的里程碑页签入口。 | SKIPPED（当前入口不可见） | 源码静态核对；不模拟不可见热区。 |
| MILESTONE-NOOP-01 | Godot 命令没有服务器、账号或密码参数；审计未启动或连接 ServerCore，也未触发进度通知或领取。源库与副本哈希相同；测试目录无 Users.db；Godot/Xvfb 已停止。 | PASS | 隔离路径、权限、哈希和停止记录；未公开原始日志。 |
| 构建 | `dotnet build GodotClient/ZirconClient.csproj` 成功，0 errors、6 warnings。 | PASS | 构建输出留在执行端。 |

## 结论与边界

本轮只验证了可见窗口壳的固定标题与领取按钮中英文资源。MilestoneInfo 与其任务定义当前均为空，因此没有动态 Milestone 文本映射或实际达成提示可验；空壳截图不代表真实里程碑完成状态。当前 F700 里程碑页也没有可见标签入口。若 System.db 以后加入 MilestoneInfo，需重新审计 `Title/Description/Task` 的中文映射和弹窗长文本布局。

窗口壳截图仅含控件，无凭据、聊天或个人资料。PNG 仅有 IHDR、sRGB、IDAT、IEND 块，没有文本元数据。