# 测试计划 · Zircon / PC 经典界面 / Quest 动态文本中文化

- 目标与范围：审计 QuestInfo 与 QuestTask 当前可见文本在 `QuestDialog`、NPC 任务列表/详情和任务追踪器中的显示。中文模式覆盖任务类型、任务名、任务说明、目标描述、来源/地图连接词及进度/完成状态；英文模式保留数据库原文和既有英文措辞。仅修改客户端显示层，不改 System.db、服务器数据或共享定义。
- 任务日志复用同一 QuestInfo/QuestTask 文本；本轮通过共享格式化与名称断言覆盖该消费路径，不登录或执行实际任务操作。
- NPC 任务起止位置也包括 `NPCInfo.RegionName` 的地图名、文件码和 `MapRegion.Description`；中文翻译地图/区域文本并保留文件码，英文逐字回退。
- 对应源码版本或分支：Zircon `fix/npc-dialog-layout-20261202`；计划对应当前 QuestInfo / QuestTask 数据显示路径，源码提交 SHA 在报告中记录。
- 测试环境、客户端数量、角色与数据准备：HX90/Linux；一个 Godot 客户端审计进程，不启动 ServerCore、不登录、不连接服务端。每个语言态使用全新临时 XDG 目录和只读临时 System.db 副本，显式设置 `MIR3_EI_ROOT` 指向副本根目录。审计覆盖当前库所有 QuestInfo/QuestTask，并用确定性任务样例覆盖当前库缺少的任务类型或进度分支。截图裁剪到任务窗口，不含账号、聊天或个人资料。
- 执行顺序、分工及前置条件：先推送本计划，再提交并构建客户端变更；随后分别启动中文与英文客户端审计，确认进程工作目录、资源根目录、数据库副本权限和 `System.db` 哈希；显示真实任务数据或只读审计样例，逐项核对文本与布局并截图。结束后停止 Godot/Xvfb，确认副本哈希未变并删除临时 XDG/数据库目录。不得执行接受、完成、放弃任务或领取奖励操作。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| QUEST-TEXT-ZH-01 | 中文态遍历当前 System.db 中全部可见任务名、叙述字段、任务类型、目标及进度文本；覆盖 KillMonster、GainItem、VisitRegion、目标来源/地图、完成状态。 | 所有客户端生成的固定词语为中文；数据库驱动文本按映射显示中文；道具、怪物、NPC、地图名使用既有本地化映射；数字和占位符值正确。 | 中英文审计断言、脱敏后的任务窗口截图、覆盖计数。 |
| QUEST-TEXT-JOURNAL-01 | 对当前任务数据核验任务日志消费的 QuestName、QuestType、叙述和目标格式化值。 | 名称、类型及共享文本本地化，英文态仍逐字回退到原值。 | 只含条数与结果的本地化断言摘要。 |
| QUEST-TEXT-EN-01 | 英文态对相同数据和任务分支执行审计。 | 数据库文本及任务语句逐字保留英文回退，任务数量/进度格式正确。 | 英文回退断言及必要的裁剪截图。 |
| QUEST-TEXT-DATA-01 | 遍历 QuestInfo 的 QuestName、AcceptText、ProgressText、CompletedText、ArchiveText 与 QuestTask 的 MobDescription / MonsterDetails / RegionParameter。 | 当前 System.db 的每个可见原文都有明确的中文映射或已是中文；英语输出与源值相同；无漏审记录。 | 只含条数与映射覆盖结果的审计摘要，不公开原始数据库或日志。 |
| QUEST-TEXT-LOC-01 | 遍历全部 QuestInfo 的起始/交付 NPC 区域名。 | 中文地图名和区域名已本地化、原数字文件码保留；英文态等于 `NPCInfo.RegionName` 原文。 | 只含条数和结果的本地化断言摘要。 |
| QUEST-TEXT-NOOP-01 | 两种语言态退出后比较只读副本，并检查进程。 | System.db 哈希不变；无 ServerCore、Users.db、服务端连接或任务状态变更；临时目录清理完成。 | 副本哈希/权限摘要及进程停止记录。 |

PASS 要求中文与英文所有断言通过，截图无裁切或隐私数据，数据库副本保持不变，且没有任务接受、完成、放弃或领奖操作。若当前数据库缺少某种任务分支，必须以确定性只读样例覆盖并在报告中标明。
