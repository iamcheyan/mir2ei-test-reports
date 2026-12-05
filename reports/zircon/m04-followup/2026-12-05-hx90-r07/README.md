# M04 邮件缺陷修复构建状态；实机回归等待安全重登

- 记录时间：2026-12-05 18:35 JST。
- 平台：hx90，Godot 4.6.3 Mono；沿用现有 loopback 服务与 QaDecA/B/C 普通客户端。
- 结果：**IN_FIX**。修复已构建，`MailSend` 的同路径实机回归尚未执行。

## 修复与构建

`GodotClient/Controls/CommunicationDialog.cs` 将当前金币输入控件保存到 `_gold` 字段；换页时清空旧引用；常驻发送按钮的回调与 `UpdateSendState()` 改为读取当前页面字段。切回“写邮件”页时，按钮不再读取已释放的上一页输入框。

当前 QA 分支提交：[`bc34a7e6e8f14f537070b4249d1be5124e50b825`](https://github.com/iamcheyan/Zircon-Godot/commit/bc34a7e6e8f14f537070b4249d1be5124e50b825)。构建命令 `dotnet build GodotClient/ZirconClient.csproj` 成功：0 errors、6 warnings。

## 实机回归阻塞

QaDecB 仍运行修复前已加载的客户端进程；本轮没有重启 B。当前工具环境没有可安全重登 QaDecB 的受保护启动输入；没有读取任何凭据。为避免将其他账号或默认测试账号带入 loopback，未启动替代客户端。ServerCore 与 A/C 保持运行。

因此 BUG-002 保持 `IN_FIX`，没有声称修复后的 `MailSend` 已在运行服成功。获得受保护的 B 端启动配置后，需仅重启 B，并按 r06 的“切换页 → 返回写邮件 → 发送”路径复测。

## 隐私

没有公开原始日志、账号名、凭据、数据库内容或截图。
