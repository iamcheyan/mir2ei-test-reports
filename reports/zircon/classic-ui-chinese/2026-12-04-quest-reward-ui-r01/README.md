# Zircon PC 经典任务奖励界面数据边界审计

- 执行日期与时区：2026-12-04，JST。
- 客户端源码：[`5cf9b2b4abbe7e8f1c9862ca7ab43705874c34ab`](https://github.com/iamcheyan/Zircon-Godot/commit/5cf9b2b4abbe7e8f1c9862ca7ab43705874c34ab)，新增只读奖励数据审计入口；产品奖励与任务代码未改。
- 计划：[QuestInfo.Rewards 奖励界面验收计划](../../../../plans/zircon/quest-reward-ui-localization.md)，计划修订提交 `1f9acaddcc41860e390b439f7754e6d81fcb4b37`。
- 平台与模式：Linux、Godot 4.6.3、.NET 10；PC 800×600、`UITestScene` 离线运行；不登录，不提供服务器或账号参数。
- 隔离数据：中文、英文使用全新临时 XDG 根目录和只读 `System.db` 副本，分别通过 `MIR3_EI_ROOT` 加载。源库与两份副本 SHA-256 均为 `511595c3f5709d21f6d771641ce3b5730a556da2e0b1cccfe05ca07b26dda865`；Data 目录权限 `0555`，数据库文件权限 `0444`；测试根目录无 `Users.db`。结束后 Godot、Xvfb 与临时目录均已停止或清理。

## 用例结果

| 用例 | 实际 | 状态 |
|---|---|---|
| QUEST-REWARD-DATA-01 | 中文和英文审计都读取到 38 个 QuestInfo、38 条 QuestReward：普通奖励 38、Choice 奖励 0、有效 Choice 奖励 0、缺少 Item 引用 3。两种语言的计数一致。 | PASS |
| QUEST-REWARD-ZH-01 | 当前库没有可传给 QuestRewardChoiceDialog 的有效 Choice 奖励；中文奖励选择窗口没有可达的真实条目。未构造合成奖励。 | SKIPPED（Choice=0） |
| QUEST-REWARD-EN-01 | 同一数据库没有有效 Choice 奖励；英文奖励选择窗口同样无法用真实条目打开。 | SKIPPED（Choice=0） |
| QUEST-REWARD-NOOP-01 | 审计只加载临时只读 System.db；没有接受、完成、放弃或领取任务，也没有点击奖励按钮或写库。两份副本哈希未变。Godot/Xvfb 已停止。 | PASS |
| 构建 | `dotnet build GodotClient/ZirconClient.csproj` 成功，0 errors、6 warnings。 | PASS |

## 可达性边界

当前经典 F700 QuestDialog 的 `RefreshLegacyDetail()` 只显示任务描述；源码明确将现代布局的普通奖励格排除在旧版窗口之外。可选奖励弹窗由完成任务行在存在 `Choice=true` 奖励时打开；当前 System.db 没有任何此类奖励。因此本轮不能展示或断言奖励弹窗的中英文动态按钮文字，也不把现代布局或合成奖励数据算作经典界面覆盖。

38 条普通奖励中有 3 条没有有效 Item 引用。本轮只记录这个当前库边界；经典 F700 详情不显示普通奖励格，未对不可见奖励名作本地化结论。

审计没有生成可展示的奖励窗口，因此没有发布空白截图。运行期间本机另有一个不属于本审计的 ServerCore 进程；本审计未启动或连接它，且未触碰该进程。Godot 命令没有服务器、账号或密码参数，日志确认只从各自临时 `MIR3_EI_ROOT` 读取 System.db。
