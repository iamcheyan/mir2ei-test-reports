# 经典 PC HUD 聊天频道：实屏验证计划

- 目标：核对 800×600 Legacy HUD 是否提供聊天频道选择入口；若存在则记录中文选项与选中态。若经典布局隐藏模式/选项控件，记录实屏和源码证据并判为 LegacyHud 不适用，不触发隐藏控件；不发送消息。
- 环境：临时 worktree、临时 ServerCore 输出根、只读 `System.db` 副本、临时 `Users.db`；服务端只绑定 `127.0.0.1`。使用 GUI 注册的普通账号 `Sale9Probe`（`Admin=False`），凭据只从 0600 临时文件读取。
- 禁止动作：不输入聊天内容、不按 Enter 发送、不调用 GM、不交易、不购买、不操作邮件或附件、不连接外部服务器。
- 执行：进入普通世界并查看 Legacy HUD 输入条；按 `R` 打开 F350 聊天窗，记录可见控件，随后用 `Esc` 清空并关闭输入。对照 `ChatTextBox.ApplyLegacyHudLayout` 与 `LegacyChatDialog` 的可见性/按钮映射；不点击命令模板、不输入、不提交。
- 验证：停服后以只读副本比较 `Accounts/Characters/UserItems/Currencies/MailInfo`；角色物品、货币与邮件不得变化。日志不得出现玩家聊天请求。无频道选择器时记录 LegacyHud N/A，并用源码说明现代 ChatTextBox 模式控件与 F350 命令模板的区别。
