# 测试计划 · Zircon / PC 经典界面 / MilestoneDialog 动态文本

- 目标与范围：审计当前 `System.db` 的真实 `MilestoneInfo.Title/Description/Task`，覆盖可达的 MilestoneDialog 达成提示。经典 F700 QuestDialog 的里程碑页签在 `ApplyLegacyEiLayout()` 中透明隐藏，覆盖层只显示“当前任务/已完成任务”两个页签；该页记为不可达，不把代码分支当作可见覆盖。
- 固定文案：MilestoneDialog 窗口标题使用既有 `QuestDialogMilestonesTitleAchievedLabel`，领取按钮使用 `MilestoneUi231Label`；中英文分别显示各自资源原文。
- 源码分支与计划基线：Zircon `fix/npc-dialog-layout-20261202`，计划时源码 SHA `d02550c1739f503a727bf29f25de69debd33f4bb`。
- 测试环境与数据准备：Linux，Godot PC 800×600，`UITestScene` 离线审计。中文、英文分别使用全新临时 XDG 目录和只读 `System.db` 副本，并设置 `MIR3_EI_ROOT`。不启动 ServerCore、不登录、不连接服务端；不使用 `Users.db`。
- 运行时呈现方式：标题、说明和任务文本必须来自当前 System.db。若库中有真实定义，离线预览用 MilestoneInfo 构造临时 ClientUserMilestone 快照并打开达成提示；该快照只供渲染，不写库、不发包、不触发进度或领取。若库中无定义，不构造假记录；动态字段用例跳过，但可单独打开空窗口壳核对固定标题/按钮，不将其算作动态内容覆盖。

| 用例 | 操作步骤 | 预期结果 | 证据 |
|---|---|---|---|
| MILESTONE-DATA-01 | 加载当前 System.db，统计 MilestoneInfo、关联任务、唯一标题/说明/任务文本及英文文本数。 | 只检查真实记录；英文态显示原文，中文态每条可见英文文本都有中文映射。 | 中英文断言计数和只读副本 SHA-256。 |
| MILESTONE-FIXED-01 | 中英文态分别实例化空的 MilestoneDialog 窗口壳，不调用 ShowMilestone。 | 窗口标题和领取按钮逐项匹配 Lang 资源；不填入虚构 MilestoneInfo。 | 800×600 中英文固定文案截图。 |
| MILESTONE-ZH-01 | 中文态用当前库的真实 MilestoneInfo 打开 MilestoneDialog 达成提示。 | 动态标题、说明、任务均中文；800×600 无裁切、重叠。无定义时记 `SKIPPED`。 | 800×600 中文达成提示截图（如可达）。 |
| MILESTONE-EN-01 | 英文态以同一 MilestoneInfo 复核。 | 动态字段逐字回退 System.db 原文；布局相同。无定义时记 `SKIPPED`。 | 800×600 英文截图与逐字回退断言（如可达）。 |
| MILESTONE-UI-01 | 静态核对 F700 第三里程碑页签的可见入口。 | 已有 F700 模式将全部页签按钮透明化，覆盖层只加两个任务页签；因此当前经典界面无可见里程碑页入口，本用例记 `SKIPPED`，不模拟隐藏热区点击。 | `ApplyLegacyEiLayout()` 与 `LegacyQuestTabOverlay` 源码证据。 |
| MILESTONE-NOOP-01 | 退出两种语言态后核对只读副本并清理。 | 不触发 Notify、领取或服务端操作；System.db 哈希不变，Godot/Xvfb 已停止，临时目录删除。 | 进程停止记录、权限和哈希摘要。 |

- PASS 要求固定标题/按钮在中英文空窗口壳中通过；若当前库有 MilestoneInfo，全部非空可显示文本也须通过双语断言和布局复核。经典 QuestDialog 里程碑页因无可见入口而明确 `SKIPPED`。空数据时不使用合成定义或虚构内容。截图不得含凭据、聊天或个人资料。