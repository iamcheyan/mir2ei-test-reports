# Zircon PC 经典界面 HelpDialog 空态审计

- 执行日期与时区：2026-12-04，JST。
- 客户端源码：[`c6516ce8fc8addfa3e19903fdc091da6fff5ad5e`](https://github.com/iamcheyan/Zircon-Godot/commit/c6516ce8fc8addfa3e19903fdc091da6fff5ad5e)，新增离线 UI 审计入口；HelpDialog 产品代码未改。
- 平台与模式：Linux、Godot 4.6.3、.NET 10；`UITestScene`，Xvfb，窗口 800×600；不登录、不连接服务端。
- 数据：中文、英文分别使用独立临时 XDG 根目录和只读 `System.db` 副本。源库与两份副本 SHA-256 均为 `511595c3f5709d21f6d771641ce3b5730a556da2e0b1cccfe05ca07b26dda865`；副本文件权限 `0444`、Data 目录权限 `0555`。两个测试目录中均无 `Users.db`。
- 计划：[HelpDialog 空数据验收计划](../../../../plans/zircon/help-dialog-text-localization.md)。

## 用例结果

| 用例 | 操作与预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|
| HELP-ZH-01 | 中文态加载当前 System.db；HelpInfo、HelpPageInfo、HelpItemInfo 均为空时显示既有中文空态。 | 数据清点和运行时断言均为 0/0/0；HelpDialog 显示“帮助 / 当前没有可用的帮助内容。”，窗口尺寸 720×401，800×600 画面内无裁切。 | PASS | [中文空态截图](screenshots/help-empty-state-zh-800x600.png) |
| HELP-EN-01 | 英文态加载同一数据库；保留 EnglishMessages 的空态原文。 | 数据仍为 0/0/0；标题为“Help”，正文逐字为“No help content is currently available.”，无裁切。 | PASS | [英文空态截图](screenshots/help-empty-state-en-800x600.png) |
| HELP-UI-01 | 核查 HelpDialog 的经典入口及空态窗口。 | 源码确认 `KeyBindAction.HelpWindow` 绑定 H；`MenuDialog.HelpButton` 回调至 `GameScene.Game?.OpenHelpDialog()`，该方法打开同一 HelpDialog。自动审计断言 H 映射和帮助按钮存在；离线预览通过 `WindowManager.Open` 展示真实 HelpDialog 控件，未模拟游戏内按键或鼠标点击。 | PASS（入口源码核查；控件离线实屏） | 两张 800×600 截图见上。 |
| HELP-ISO-01 | 使用隔离数据并检查停止状态和副本。 | Godot 命令未带服务器、账号或密码参数；日志中的数据库来源为各自临时 `MIR3_EI_ROOT`。审计未启动或连接 ServerCore。清理时观察到一个本审计之外的 ServerCore 进程，未触碰。源库与副本哈希相同，测试目录无 Users.db，Godot 与 Xvfb 均已停止。 | PASS（离线审计；观察到的外部进程未使用） | 运行日志未公开；副本哈希与权限见本节。 |

## 结论与边界

当前 System.db 的 HelpInfo、HelpPageInfo、HelpItemInfo 集合均为空，因此本轮没有动态帮助正文、分页标题或条目内容可翻译；不构造假数据，也不把固定空态文案表述为动态数据映射覆盖。现有中英文固定空态已通过界面断言与截图复核。若后续加入帮助记录，需再验数据文本映射、分页和长文本布局。

截图仅显示帮助窗口，不含凭据、聊天或个人资料。PNG 仅有 IHDR、sRGB、IDAT、IEND 块，没有文本元数据。