# 经典 HUD 聊天频道入口：实屏结果 r01（LegacyHud N/A）

## 结论

经典 800×600 `LegacyHud` 输入条没有可见频道选择器。`ChatTextBox.ApplyLegacyHudLayout()` 明确隐藏 `_modeButton` 与 `_optionsButton`，运行截图显示只有空输入条；因此本轮不能把隐藏的现代聊天模式控件判作经典 HUD 已验或缺陷。现代 `ChatTextBox` 的频道模式未纳入本次 LegacyHud 验证。

`R` 打开的 F350 `LegacyChatDialog` 有六个图标按钮，但它们是向输入框插入喊话/拒聊命令模板，不是频道切换：`@拒绝 `、`!`、`!!`、`!~`、`@拒绝私聊`、`@拒绝行会聊天`。源码 tooltip 为中文。此次只查看窗口，没有点击命令模板、输入或发送消息。

## 执行与证据

- 使用普通账号 `Sale9Probe`（`Admin=False`），800×600 Godot PC 客户端连接临时 ServerCore `127.0.0.1:27109`；服务器工作目录为临时 `/tmp/zircon-sale9.m0CZ2J/server/app`，仅监听 loopback `27109/27110`，System.db 为只读副本。
- 初始欢迎框关闭后查看 HUD 输入条；按 `R` 打开 F350，确认输入为空且六个图标可见；按 `Esc` 清空并关闭输入。没有按 Enter、没有输入文本。
- 客户端/服务端日志未显示玩家聊天请求；服务端对 `Sale9Probe` 的匹配日志只有 StartGame。
- 停服后只读 MirDB：前后均为 1 account、1 character、3 UserItem、5 UserCurrency、0 MailInfo、Gold 0、`Admin=False`；角色位置保持 `(477,407)`，三件初始物品未变。

## 截图

- [Legacy HUD 空聊天输入条](screenshots/HUD-chat-input-only-800x600.png)
- [F350 空输入与六个命令图标](screenshots/F350-chat-icons-empty-input-800x600.png)

验证计划：[hud-chat-channels.md](../../../plans/zircon/hud-chat-channels.md)。覆盖台账已记录经典 HUD 不暴露频道选择器；现代 UI 的 `ChatTextBox` 频道模式仍未验。
