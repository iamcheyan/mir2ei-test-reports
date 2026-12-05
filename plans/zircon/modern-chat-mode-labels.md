# 现代 PC 聊天模式标签：实屏验证计划

- 目标：在现代 `--zircon-ui` PC 界面逐项查看 `ChatTextBox` 七个模式按钮的中文标签；仅切换模式，不输入或发送聊天内容。
- 环境：临时 worktree、临时 ServerCore 输出根、只读 `System.db` 副本、临时 `Users.db`；服务器仅绑定 `127.0.0.1`。使用 GUI 普通账号 `Sale9Probe`（`Admin=False`），凭据只从 0600 临时文件读取。
- 禁止动作：不填写或提交消息，不调用 GM，不交易/买卖/修理，不操作邮件或附件，不连接外部服务器。
- 执行：用 `--zircon-ui --lang CHINESE` 登录，打开聊天条后记录初始模式标签；逐次点击模式按钮观察七个标签，按 Esc 关闭，不按 Enter。若标签与 `ChatMode` 或对应翻译资源不匹配，记录实屏和源码证据。
- 验证：客户端/服务端日志无玩家聊天请求；停服后核对 `Accounts/Characters/UserItems/Currencies/MailInfo` 无变化。代码修正后须构建并再次打开实际现代 PC 聊天条复验。
