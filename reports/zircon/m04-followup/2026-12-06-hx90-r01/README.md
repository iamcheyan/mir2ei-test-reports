# M04 邮件页切换后 B 端回归续测 r01

日期：2026-12-06。结论：`BLOCKED`，BUG-002 仍为 `IN_FIX`。

## 环境

- 仅重启 QaDecB，并从当前 QA worktree 启动修复后的客户端；B 重新连接 `127.0.0.1:7000`。
- ServerCore 与 A/C 保持原进程运行，未重启。
- 使用受保护的 B 启动配置；未读取密码文件内容，也未在报告中记录账号标识或密码。

## 续测结果

- 现代 Friends/Mail CommunicationDialog 可打开。
- 通过普通 UI 的 Send Mail → Blocked → Send Mail 路径完成页重建。
- 收件人输入没有进入表单；未点击发送，未发出 MailSend 请求，也没有给 QaDecA 投递邮件。
- 因表单未能填入，未验证页切换后的发送校验，不能把 BUG-002 标为 `FIXED_VERIFIED`。

本报告不包含原始客户端/服务器日志或截图。后续需在能把文本输入实际送入 B 窗口表单的 UI 会话中完成发送与 A 端收件验证。
