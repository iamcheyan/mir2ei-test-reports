# M13 N/S 键位复测（含源码核对）

- 记录时间：2026-12-05 01:21 JST（2026-12-05 01:52 JST 更正）。
- 平台：hx90，PC Godot 4.6.3 Mono；客户端与服务端基线 Zircon `7e84b360`；客户端为默认 EI/legacy UI 模式。
- 环境：只操作 QaDecB；未改设置、物品、金币、代码或数据库，客户端保持运行。

## 结果（更正后）

| 按键 | 结果 | 实际 |
|---|---|---|
| `N` | KNOWN_LIMIT（设计行为） | EI/legacy 模式下 `N` 打开的是设置窗（`환경설정`），不是菜单。源码 `GameScene.cs:11934`：`if (AutoLoginArgs.LegacyUi && key.Keycode == Key.N ...) OpenConfigDialog();`。四个开关保持原值：BGM ON、效果音 ON、环境音 OFF、阴影透明 OFF。见[设置窗](screenshots/menu-settings-window.png)。 |
| `S` | KNOWN_LIMIT（设计行为） | EI/legacy 模式下裸 `S` 打开坐骑窗（`HorseDialog`，底部`@上马/@遛马/@收马/@遛马`）。源码 `GameScene.cs:11969`，注释明确“裸 S 在现代键位表用作仓库入口，因此只在旧版 UI 模式下覆盖它”。见[坐骑窗](screenshots/storage-window.png)。 |
| 仓库 | BLOCKED | 本轮没有经 NPC 正常打开仓库；`S` 在 legacy 下不是仓库入口，因此未测存取。 |
| 关闭窗口 | PASS | 两个窗口均用其 X 关闭，回到世界画面。 |

## 更正说明

本报告初版把 `N`/`S` 分别记为“应打开菜单/仓库但打开别的窗口”，属于**归因错误**：这两条是 legacy UI 的既定键位映射，不是缺陷。原始截图保留不改；结论改按源码与实测一致处理。

## 范围与隐私

截图仅裁剪到窗口本身；未见角色名、坐标、聊天、凭据或个人资料。未做购买、存取、骑乘或设置修改。