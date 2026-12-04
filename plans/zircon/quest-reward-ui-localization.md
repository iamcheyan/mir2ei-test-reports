# 测试计划 · Zircon / PC 经典界面 / QuestInfo.Rewards 奖励文字

- 目标与范围：核对当前 `System.db` 的真实 `QuestInfo.Rewards` 数据，以及经典 QuestDialog 完成任务行所打开的 `QuestRewardChoiceDialog` 固定提示、奖励物品名与数量。中文显示层使用现有 `Item.Local()`；英文态保留 EnglishMessages 与物品名原值。经典 F700 QuestDialog 详情只显示任务描述，不显示现代布局的普通奖励格；本轮只对普通奖励做数据清点，不宣称其在经典窗口中可见。
- 文本边界：选奖窗标题和提示来自 `Lang`；奖励按钮按 `Item.Local() x{Amount}` 显示。只使用当前数据库中的 QuestInfo、QuestReward 与 ItemInfo，定义只读、不改 System.db。
- 源码分支与计划基线：Zircon `fix/npc-dialog-layout-20261202`，计划时源码 SHA `e53f7f8a6ddbad628a6da37b6f7ffc05e4545dbd`。
- 测试环境与数据准备：Linux，Godot PC 800×600，`UITestScene` 离线审计。中文、英文分别使用全新临时 XDG 目录和只读 `System.db` 副本，并设置 `MIR3_EI_ROOT`。不启动 ServerCore、不登录、不连接服务端；不使用 `Users.db`。
- 运行时呈现方式：`QuestRewardChoiceDialog.Open` 接收当前 System.db 的真实 QuestInfo 与 `Choice=true` 奖励；离线 UI 预览随后将真实控件挂到 UITestScene。无需构造 Quest 状态，不点击按钮、不发包、不接受/完成/放弃/领奖。若库中没有有效 Choice 奖励，不伪造条目，选奖窗口用例记为 `SKIPPED`。

| 用例 | 操作步骤 | 预期结果 | 证据 |
|---|---|---|---|
| QUEST-REWARD-DATA-01 | 加载当前 System.db，统计 QuestInfo、奖励行、普通奖励、可选奖励及无效物品引用。 | 数量来自只读库；不构造奖励定义；选取可实际显示的 QuestInfo 作为预览对象。 | 中英文运行日志的数据计数与数据库副本 SHA-256。 |
| QUEST-REWARD-ZH-01 | 中文态用当前库的有效可选奖励打开 QuestRewardChoiceDialog。 | 标题“选择任务奖励”、提示“请选择一个奖励：”为中文；每个按钮显示真实物品的中文名和对应数量，无裁切或重叠。无真实可选奖励时记 `SKIPPED`。 | 800×600 可选奖励截图（如可达）。 |
| QUEST-REWARD-EN-01 | 英文态用同一库和同一奖励行复核。 | 固定提示逐字使用 EnglishMessages；物品名保留英文回退/数据库原文，数量与中文态对应。无真实可选奖励时记 `SKIPPED`。 | 800×600 英文可选奖励截图（如可达）。 |
| QUEST-REWARD-NOOP-01 | 退出两种语言态后核对只读副本并清理。 | 未点击接受/完成/放弃/领奖；无服务端连接或数据库写入；临时 System.db 哈希不变，Godot/Xvfb 已停止。 | 进程停止记录、权限与哈希摘要。 |

- PASS 要求真实有效可选奖励的双语按钮文本和布局断言通过；若当前库没有有效可选奖励，必须将两个选奖窗用例标记为 `SKIPPED` 并报告实际奖励行边界。不得用合成奖励冒充覆盖。截图不得含凭据、聊天或个人资料。