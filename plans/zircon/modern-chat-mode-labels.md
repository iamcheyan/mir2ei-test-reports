# 现代 PC 聊天模式标签：实屏验证计划

- 目标：在现代 `--zircon-ui` PC 界面逐项查看 `ChatTextBox` 七个模式按钮的中文标签；仅切换模式，不输入或发送聊天内容。
- 环境：优先尝试隔离 loopback 普通玩家会话；若 `--zircon-ui` 登录页没有可见登录控件，则用同一临时 worktree 的真实 `UITestScene.tscn --window-chrome-audit` 渲染 `ChatTextBox` 控件，注明该范围不包含完整登录流程。使用 `MIR3_EI_ROOT` 临时资源目录，不读取或输入凭据。
- 禁止动作：不填写或提交消息，不调用 GM，不交易/买卖/修理，不操作邮件或附件，不连接外部服务器。
- 执行：先尝试 `--zircon-ui --lang CHINESE` 登录并打开聊天条；登录控件不可见时停止该路径，改由 `UITestScene.tscn --window-chrome-audit --lang CHINESE` 打开真实 `ChatTextBox`。记录初始模式标签，逐次点击模式按钮观察七个标签，按 Esc 关闭；不输入、不按 Enter。
- 验证：运行日志不得出现聊天提交；无服务器路径时以控件截图/语言资源映射作为本轮证据，并明确 UI harness 与完整游戏登录的边界。代码修正后构建并再次运行 harness 复验。
