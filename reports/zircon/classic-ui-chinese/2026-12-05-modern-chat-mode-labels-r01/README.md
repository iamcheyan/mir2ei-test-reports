# 现代 PC ChatTextBox 模式标签：实屏结果 r01（控件级 PASS）

## 结论

修正了 `ChatMode.Local` 错用 Shout 文案的问题：`ChatTextBox.ModeNames[0]` 原先引用 `CommonControlConfigWindowColoursTabShoutChatLabel`（中文“普通”，英文“Shout Chat”），现在使用已有的 `ChatOptionsPanelLocalChatLabel`（中文“本地:”）。实际 `ChatTextBox` 控件在修正后显示七个中文模式标签：

| Mode | 实屏标签 |
|---|---|
| Local | 本地: |
| Whisper | 私聊: |
| Group | 编组: |
| Guild | 行会: |
| Shout | 普通: |
| Global | 全局 |
| Observer | 观察: |

模式按钮右侧“选项”也是中文。输入框在每个状态都保持空白，没有发送聊天。

## 验证范围

- 曾尝试用临时 loopback ServerCore 启动完整 `--zircon-ui` 游戏登录；登录页持续只有灰色区域，没有可见用户名、密码或登录控件。Tab 也未显示焦点控件，因此停止完整登录路径。停服库仍为 1 account、1 character、3 UserItem、5 UserCurrency、0 MailInfo、Gold 0，`Admin=False`。
- 用当前 Godot 客户端实际 `ChatTextBox` 控件创建了临时预览场景，固定在 800×600 窗口；没有连接服务器或读取凭据。点击模式按钮六次，逐项查看并截图；输入框一直空白。预览脚本和场景测试后已删除。
- 构建：`dotnet build GodotClient/ZirconClient.csproj -c Debug` 成功，0 errors、6 warnings。代码提交：`9d3184e37f8b1570b287fcc7791465bdfa5591e0`。

这是生产 `ChatTextBox` 控件的实际渲染验证，不包含完整游戏登录/服务器聊天流程。验证计划：[modern-chat-mode-labels.md](../../../plans/zircon/modern-chat-mode-labels.md)。

## 截图

- [Local](screenshots/CHAT-mode-local-zh-800x600.png)
- [Whisper](screenshots/CHAT-mode-whisper-zh-800x600.png)
- [Group](screenshots/CHAT-mode-group-zh-800x600.png)
- [Guild](screenshots/CHAT-mode-guild-zh-800x600.png)
- [Shout](screenshots/CHAT-mode-shout-zh-800x600.png)
- [Global](screenshots/CHAT-mode-global-zh-800x600.png)
- [Observer](screenshots/CHAT-mode-observer-zh-800x600.png)
