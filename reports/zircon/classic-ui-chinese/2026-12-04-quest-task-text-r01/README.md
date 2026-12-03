# Zircon PC 经典任务界面动态文本中文化复测

- 执行日期：2026-12-04（JST）。
- 源码分支与提交：[fix/npc-dialog-layout-20261202](https://github.com/iamcheyan/Zircon-Godot/tree/fix/npc-dialog-layout-20261202)，源码 SHA [`f9410e5a5711b51f860b19042f27e19de9205318`](https://github.com/iamcheyan/Zircon-Godot/commit/f9410e5a5711b51f860b19042f27e19de9205318)。
- 验收计划：[Quest 动态文本计划](../../../../plans/zircon/quest-task-text-localization.md)，计划提交 SHA `1f4245287ac4af1b2e4371306a1b590c8e5060d3`。
- 平台与客户端：Linux、Godot 4.6.3 / .NET 10、PC 窗口 800×600；中文和英文各运行一个离线 UI 审计进程。未启动 ServerCore、未登录、未连接服务端。
- 本次改动：客户端映射 34 个英文 QuestName 和 149 条唯一任务叙述/目标/区域文本；本地化 Kill/Collect/Goto、来源、地图连接、进度与完成状态；复用现有物品、怪物、NPC、地图译名。F700 页签覆盖为“当前任务 / 已完成任务”，经典列表行限于 200px 并移除超长操作提示，NPC 详情和追踪器按词换行。英文模式保留数据库原文和原有任务语句。

| 用例 | 实际结果 | 状态 |
|---|---|---|
| `QUEST-TEXT-ZH-01` | `[UIQuestTextAudit] PASS lang=CHINESE`；38 QuestInfo、34 英文任务名、239 条非空文本字段，其中 209 条含英文正文且 209 条均显示为中文；45 条挂接任务目标覆盖 KillMonster 28、GainItem 14、VisitRegion 3。 | PASS |
| `QUEST-TEXT-EN-01` | `[UIQuestTextAudit] PASS lang=ENGLISH`；相同 209 条英文正文与 45 条任务目标逐字回退，进度与完成状态格式保持原文。 | PASS |
| `QUEST-TEXT-JOURNAL-01` | 任务日志共用的 QuestName、QuestType、GetQuestText 与 GetTaskText 映射均通过两种语言断言。 | PASS |
| `QUEST-TEXT-LOC-01` | 76 个起止 NPC 区域名中，中文地图/区域名已本地化并保留文件码；英文值等于 `NPCInfo.RegionName` 原文。 | PASS |
| `QUEST-TEXT-ART-01` | 800×600 实屏显示 QuestDialog、NPC 任务详情和追踪器；中文页签与任务文本可读，说明/目标不压住右侧装饰。英文界面保留 `QUESTS / DONE QUESTS`，长句按词换行。 | PASS |
| `QUEST-TEXT-NOOP-01` | 未执行任务接受、完成、放弃或领奖；无 ServerCore、Users.db 或服务端连接。两份只读 System.db 副本与源库校验和一致。 | PASS |
| `UIQuestAudit` | 现有 QuestDialog 布局、观察者/索引保护和奖励选择保护检查通过。 | PASS |
| 构建 | `dotnet build GodotClient/ZirconClient.csproj` 成功，0 errors、6 warnings。警告来自现有 nullable 标注和未使用变量。 | PASS |

## 数据边界

System.db 有 46 条全局 QuestTask，其中 45 条挂接到 38 条 QuestInfo。`QuestTask #35` 没有 Quest 关联，也没有物品、区域、怪物或 MobDescription；当前任务 UI 无法显示该行。审计单独记录该孤立定义，没有为不可见文本添加映射。

英语界面中，部分 NPC 专名本身在 System.db 存为中文（例如 `杂货商`）；英语断言确认这些值原样回退。系统库没有对应英文 NPC 专名映射，因此截图会混合该原始专名与英文叙述。

## 隔离与证据

每个语言态使用全新的临时 XDG 配置/数据/缓存/状态目录，并设置 `MIR3_EI_ROOT` 指向隔离资源根。Godot 日志确认 System.db 从各自临时 `Data/System.db` 加载；目录权限为 `0555`、数据库文件权限为 `0444`。测试前后两份副本 SHA-256 均与源库一致：

`511595c3f5709d21f6d771641ce3b5730a556da2e0b1cccfe05ca07b26dda865`

未发现 Users.db。进程工作目录为选定源码 worktree；lsof 未显示数据库用户文件或 TCP/UDP socket。用于显示 F700 的旧版图像资源只读加载，任务状态和数据库未写入。测试结束后 Godot、Xvfb、临时 XDG 目录及只读数据库副本均已停止或删除。

逐张审阅两张 800×600 截图：只有合成任务数据和游戏 UI，无账号凭据、私人聊天或个人资料。PNG 只有 IHDR、sRGB、IDAT、IEND 块，无 EXIF 或文本元数据。

![中文任务窗口与追踪器](screenshots/quest-dialog-cn-800x600.png)

![英文任务窗口与追踪器](screenshots/quest-dialog-en-800x600.png)
