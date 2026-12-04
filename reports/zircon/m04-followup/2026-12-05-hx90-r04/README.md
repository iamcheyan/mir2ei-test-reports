# M04 邮件发送失败归因复测（收件人输入不可靠）

- 记录时间：2026-12-05 04:46 JST。
- 平台：hx90，PC Godot 4.6.3 Mono；客户端与服务端基线 Zircon `7e84b360`；客户端为默认 EI/legacy UI。
- 环境：只操作 QaDecB 的邮件窗口；未改物品、金币或数据库；所用收件人/主题/正文均为合成测试值。

## 结果

| 检查项 | 结果 | 实际 |
|---|---|---|
| 邮件窗口与字段可达 | PASS | `写邮件`页正常打开，收件人/主题/正文/发送按钮均可见，主题与正文能填入（`M04AB02`、`M04-synthetic-B-to-A-retry`）。 |
| 收件人字段输入可靠性 | **BUG（P2）** | 在同一字段连续两次清空后输入同一字符串 `QaDecA`（间隔 350ms/字符），两次实际落盘内容不同且都严重畸变（一次 `O=Dp-A`，一次 `@-Dp-A`）。见[第 1 次](screenshots/recipient-typing-1.png)与[第 2 次](screenshots/recipient-typing-2.png)。 |
| 邮件是否真的发出 | BLOCKED（由上游缺陷导致） | 点击`发送`后客户端 `MailSend` 事件计数始终为 0（`0 → 0`），未发包。 |

## 根因链（源码已核）

1. 客户端发送前校验：`CommunicationDialog.IsMailSendValid` 要求 `Globals.CharacterReg.IsMatch(_recipient.Text)`；不匹配则发送按钮保持禁用、不发包（`GodotClient/Controls/CommunicationDialog.cs:813-819`）。
2. 该正则只允许字母/数字/CJK/<>, 不允许 `-`、`=`、`@` 等符号（`LibraryCore/Globals.cs:48-51`）。
3. 收件人字段的实际内容因输入丢字符而变成含非法字符的畸形串，于是正则不匹配 → 按钮禁用 → 0 次 `C.MailSend`。

因此前轮把 A→B、B→C 邮件判为"发送后收件箱为空（FAIL）"，其真实原因不是收发链路，而是**收件人字段无法可靠输入**，导致请求根本没发出。

## 结论

- `MailSend` 服务端逻辑本身未被证明有缺陷（`PlayerObject.MailSend` 对 `Gold`、`Recipient`、`Subject`、`Message` 的校验与 10 秒 `MailTime` 冷却均属既有规则）。
- 当前阻塞是客户端文本输入缺陷（收件人字段丢字符/错字），使邮件用例无法以正常操作完成。

## 建议

1. 优先复核客户端文本输入在 EI/legacy 邮件窗口中的字符处理（键盘布局、Shift、事件节流），这是可复现缺陷。
2. 修复后重跑 A→B / B→C 纯文本邮件与收件箱确认。
3. 在修复前，邮件相关用例保持 BLOCKED，不应记为收发失败。

## 隐私

截图仅含合成测试字段与游戏窗口；未见真实凭据或个人聊天。未公开原始日志或数据库。