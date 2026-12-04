# 测试计划 · Zircon / PC 经典界面 / QuestInfo.Rewards 奖励文字

- 目标与范围：核对当前 `System.db` 的真实 `QuestInfo.Rewards` 数据，以及 QuestDialog 详情中的普通/可选奖励和 `QuestRewardChoiceDialog` 的固定提示、奖励物品名与数量。中文显示层使用现有 `Item.Local()`；英文态保留 EnglishMessages 与物品名原值。
- 文本边界：QuestDialog 的奖励标题、空值、可选奖励提示来自 `Lang`；选奖按钮按 `Item.Local() x{Amount}` 显示。数据库奖励定义和物品定义只读，不改 System.db。
- 源码分支与计划基线：Zircon `fix/npc-dialog-layout-20261202`，计划时源码 SHA `e53f7f8a6ddbad628a6da37b6f7ffc05e4545dbd`。
- 测试环境与数据准备：Linux，Godot PC 800×600，`UITestScene` 离线审计。中文、英文分别使用全新临时 XDG 目录和只读 `System.db` 副本，并设置 `MIR3_EI_ROOT`。不启动 ServerCore、不登录、不连接服务端；不使用 `Users.db`。
- 运行时呈现方式：奖励/物品数据必须来自当前 `System.db`。QuestDialog 仅以真实 QuestInfo/任务定义创建瞬时内存 `ClientUserQuest` 展示快照，用于显示详情；不写库、不发包、不接受/完成/放弃任务。若库中没有有效 `Choice=true` 奖励，不伪造条目，选奖窗口用例记为 `SKIPPED`。

| 用例 | 操作步骤 | 预期结果 | 证据 |
|---|---|---|---|
| QUEST-REWARD-DATA-01 | 加载当前 System.db，统计 QuestInfo、奖励行、普通奖励、可选奖励及无效物品引用。 | 数量来自只读库；不构造奖励定义；选取可实际显示的 QuestInfo 作为预览对象。 | 中英文运行日志的数据计数与数据库副本 SHA-256。 |
| QUEST-REWARD-ZH-01 | 中文态显示含实际奖励的 QuestDialog 详情；若存在有效可选奖励，再显示 QuestRewardChoiceDialog。 | “任务奖励/选择奖励”等固定文案为中文；物品名按中文映射显示，数量格式正确，无裁切或重叠。无真实可选奖励时仅跳过选奖窗。 | 800×600 任务详情及可选奖励截图（如可达）。 |
| QUEST-REWARD-EN-01 | 英文态以同一库和同一奖励行复核。 | 固定文案与物品名保留英文配置/原值，数量与中文态对应。 | 800×600 英文任务详情及可选奖励截图（如可达）。 |
| QUEST-REWARD-NOOP-01 | 退出两种语言态后核对只读副本并清理。 | 未点击接受/完成/放弃/领奖；无服务端连接或数据库写入；临时 System.db 哈希不变，Godot/Xvfb 已停止。 | 进程停止记录、权限与哈希摘要。 |

PASS 要求真实奖励定义的双语显示断言通过，QuestDialog 详情布局可读；若没有有效可选奖励，必须明确将 QuestRewardChoiceDialog 标记为 `SKIPPED`，不得用合成奖励冒充覆盖。截图不得含凭据、聊天或个人资料。