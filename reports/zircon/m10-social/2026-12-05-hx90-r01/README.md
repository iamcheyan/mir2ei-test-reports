# M10 排行榜入口复测

- 记录时间：2026-12-05 01:29 JST（01:40、02:04 JST 两次更正）。
- 平台：hx90，PC Godot 4.6.3 Mono；客户端与服务端基线 Zircon `7e84b360`；客户端为默认 EI/legacy UI。
- 环境：只操作 QaDecB；未改角色、物品、设置或数据库，客户端保持运行。

## 结果

| 用例项 | 结果 | 实际 |
|---|---|---|
| 按 `R` 打开排行榜 | KNOWN_LIMIT（设计行为） | 源码 `GameScene.cs:11841` 在 `LegacyUi` 下把裸 `R` 映射为**切换聊天记录窗**，不打开排行榜。实测按 R 出现的是可滚动的系统消息日志（“当前在线人数:3，观察者在线人数:0”）。见[首次截图](screenshots/R-opening-panel.png)。 |
| 经 HUD 菜单按钮进入排行榜 | BLOCKED | legacy HUD 的菜单按钮（源码 `MainPanel.MenuButton = CreateButton(106,107,703,85,40,38)`，屏幕中心约 (723,569)）实测打开的是设置窗 `환경설정`，不是 `MenuDialog`；源码同路径 `GameScene.cs:4960` 在 `LegacyUi` 下改为 `OpenConfigDialog()`。见[HUD 菜单按钮截图](screenshots/hud-menu-button-settings.png)。当前 legacy 布局**未观察到排行榜入口**。 |

## 更正说明

初版把 R 后出现的面板写成“观察者状态面板”，是把展开的聊天日志误认成独立窗口；第二版已改为聊天日志。本次进一步核对源码，确认 `R` 在 legacy 下就是聊天记录快捷键，因此该条从 BLOCKED 改记为 `KNOWN_LIMIT`（设计行为）。原始截图保留不改。

## 范围与隐私

截图逐张审核，只有系统消息计数、设置开关与通用按钮；无角色名单、凭据、私人聊天或坐标。未改动任何游戏数据或设置。

## 下一步

M10 仍为部分验收（目标卡前置为 M06）。排行榜入口需另行确认（可能只在现代 UI 模式提供）；婚姻、外观、Inspect、观战、师徒未测。