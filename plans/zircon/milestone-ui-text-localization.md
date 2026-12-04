# 测试计划 · Zircon / PC 经典界面 / Milestone 动态文本

- 目标与范围：审计当前 `System.db` 的 `MilestoneInfo.Title/Description/Task` 与关联任务定义；覆盖 QuestDialog 的经典里程碑页和 MilestoneDialog 达成提示。中文显示层按实际库文本查表；英文态逐字保留数据库原文。
- 固定文案：里程碑页的页签、完成/进行中状态和领取提示使用既有 `Lang` 资源。MilestoneDialog 窗口标题应使用既有 `QuestDialogMilestonesTitleAchievedLabel`，中英文分别显示资源原文。
- 源码分支与计划基线：Zircon `fix/npc-dialog-layout-20261202`，计划时源码 SHA `d02550c1739f503a727bf29f25de69debd33f4bb`。
- 测试环境与数据准备：Linux，Godot PC 800×600，`UITestScene` 离线审计。中文、英文分别使用全新临时 XDG 目录和只读 `System.db` 副本，并设置 `MIR3_EI_ROOT`。不启动 ServerCore、不登录、不连接服务端；不使用 `Users.db`。
- 运行时呈现方式：标题、说明、任务和任务定义必须来自当前 System.db。离线页面预览使用真实 MilestoneInfo 创建临时内存 `ClientUserMilestone` 展示状态；该状态仅供渲染，不写库、不发包、不触发里程碑进度或领取。若库中无 MilestoneInfo，不构造假定义，动态 UI 用例记 `SKIPPED`。

| 用例 | 操作步骤 | 预期结果 | 证据 |
|---|---|---|---|
| MILESTONE-DATA-01 | 加载当前 System.db，统计 MilestoneInfo、关联任务、唯一标题/说明/任务文本及英文文本数。 | 只检查真实记录；英文态显示原文，中文态每条可见英文文本都有中文映射。 | 中英文断言计数和只读副本 SHA-256。 |
| MILESTONE-ZH-01 | 中文态显示经典 QuestDialog 里程碑页，含真实定义的进行中、完成/待领取展示状态；打开 MilestoneDialog 达成提示。 | 动态标题、说明、任务均中文；页签/状态/领取提示和窗口标题中文；800×600 无裁切、重叠。 | 800×600 里程碑页和达成提示截图。 |
| MILESTONE-EN-01 | 英文态以同一组 MilestoneInfo 复核两个窗口。 | 动态字段逐字回退 System.db 原文；固定文案使用 EnglishMessages；布局相同。 | 800×600 英文截图与逐字回退断言。 |
| MILESTONE-NOOP-01 | 退出两种语言态后核对只读副本并清理。 | 不触发 Notify、领取或服务端操作；System.db 哈希不变，Godot/Xvfb 已停止，临时目录删除。 | 进程停止记录、权限和哈希摘要。 |

PASS 要求当前库的全部非空、可显示 MilestoneInfo 文本均通过中英文断言；空数据时如实跳过 UI，不使用合成定义。截图不得含凭据、聊天或个人资料。