# F600 行会窗八按钮中文：实屏验证 r01

日期：2026-12-05  
结果：**PASS**  
源码：`fix/npc-dialog-layout-20261202`，`02fb0c3219de8b3fea0b8fa6304b58e91b4631ca`

## 覆盖对象

台账 `docs/PC_CLASSIC_CHINESE_UI_COVERAGE.md` 的术语表把 `기타 F600 按钮` 标为“待逐项审校”，并注明“部分标签 OCR 在截图与资源帧之间存在分歧，且目前按钮坐标与回调语义静态对照不一致，先不按猜测覆盖”。本报告实屏核验 F600 八个动作按钮。

## 环境与操作

- 临时 worktree、独立 ServerCore 输出根、只读 `System.db` 副本、独立 `Users.db`；服务端仅监听 `127.0.0.1:27091`。
- 普通账号经客户端 GUI 注册、建角（`GuildProbe`），进入比奇城；**未用 GM 命令**。
- 行会窗入口：经典 HUD 的“行会”按钮（悬停提示 `行会(Ctrl+F, F)`；实测 `G` 键打开的是组队窗 `Ctrl+G`，不是行会）。

## 实测结果

F600 行会窗八个动作按钮全部为中文，无可辨 Hangul：

| 帧 | 按钮文字 |
|---|---|
| F610 | 会员升级 |
| F612 | 踢出成员 |
| F614 | 盟主转让 |
| F616 | 邀请入会 |
| F618 | 行会公告 |
| F620 | 退出行会 |
| F622 | 解散行会 |
| F624 | 关闭行会窗 |

窗口标题同为中文“行会”。

## 与静态代码的差异（已核实）

`GuildDialog.BuildLegacyActionButtons()` 里八个按钮是 `Index = -1`、`HoverIndex = -1`、仅 `PressedIndex = frame+1`，即按钮底图不叠画普通/悬停帧，美术与文字烘焙在 F600 内。`LegacyUiFrame.WindowResources` 当前只有 `ConfigDialog` 一条，因此 `LegacyTextWindow = nameof(GuildDialog)` 查不到遮罩条目——**但实屏证明这八个标签已经是中文**，说明该窗口的文字覆盖不经过这条遮罩表（另有绘制路径）。这条静态推断与实屏结论不一致，以实屏为准，已在台账注明。

## 证据

- [F600 八按钮中文（裁剪）](screenshots/GUILD-F600-buttons-zh-800x600.png)：八个标签可读，无 Hangul、无凭据。

## 结论

F600 八个动作按钮的中文覆盖**通过**；台账“待逐项审校”应改为已验，并保留“覆盖不经过 `WindowResources` 遮罩表”的实现说明。
