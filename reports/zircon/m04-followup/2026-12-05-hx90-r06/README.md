# M04 邮件页切换后发送触发已释放控件异常

- 记录时间：2026-12-05 05:24 JST。
- 平台：hx90，Godot 4.6.3 Mono；客户端与服务端基线 Zircon `7e84b360`；默认 EI/legacy UI。
- 范围：仅用 QaDecB 普通游戏界面操作；邮件字段使用合成测试内容。沿用现有 loopback 服务与三客户端，未重启、未访问或修改数据库。
- 结果：**BUG（M04 邮件发送流程）**。本轮在切换通信页后重进“写邮件”并点击“发送”，客户端验证回调访问已释放的 `LineEdit`，记录 `ObjectDisposedException`；客户端 B 的 `MailSend` 入队计数仍为 0，邮件未发送。

## 复现与结果

1. 打开通信窗口，进入“写邮件”页。
2. 切换到收件箱/黑名单页，再返回“写邮件”。
3. 填写合成测试字段并点击“发送”。
4. 表单仍留在发送页；客户端记录 `ObjectDisposedException`，调用链落在 `CommunicationDialog.IsMailSendValid` 与 `BuildSendPage` 的发送按钮回调。没有 `MailSend` 请求到达服务端。

截图在点击后拍摄。收件人和主题已遮挡；只保留合成正文、发送按钮和表单状态。未公开原始客户端日志。

![点击后仍留在写邮件页](screenshots/compose-after-send-exception.png)

## 根因

源码生命周期与运行时异常相符：

- `CommunicationDialog.ShowPage()` 清除并 `QueueFree()` `_body` 中的页控件，重置 `_recipient`、`_subject`、`_message`，但保留 `_sendButton`。
- `BuildSendPage()` 每次构造新的局部 `gold` 输入框；发送按钮的 `MouseClick` 处理器只在 `_sendButton == null` 时注册，因此处理器闭包继续捕获第一次构造的 `gold`。
- 离开页面后旧 `gold` 已释放。再次进入写邮件页会创建新输入框，但保留的按钮处理器仍调用旧闭包；发送时 `IsMailSendValid` 读取已释放控件，抛出异常。

关键源码范围：`GodotClient/Controls/CommunicationDialog.cs:377-435`、`:768-819`。本轮没有修改源码或重启客户端，缺陷保持 OPEN，等待后续修复与同路径实机回归。

## 对先前报告的更正

本报告取代 r05 对“收件人/金币字段读取不可靠、根因待定”的结论。字段截图读数确实不足以诊断；此次发送点击后的异常与源码生命周期共同确认了客户端控件引用缺陷。先前关于输入丢字符的归因仍不成立。此前收件箱为空也不能证明服务端丢信，因为请求没有发出。

## 隐私与证据

- 截图逐张审核；收件人和主题均已遮挡，正文只含合成字符串 `M04-synthetic-B-to-A`。
- 原始本地日志未发布；报告只列异常类型、方法和 `MailSend=0` 摘要。
- 截图 SHA-256：`ad567974cadb0b1dbaf35213735333a873d114f760fc9a925bea74ffb246704c`。
