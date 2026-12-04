# M13 技能书页签切换复测

- 记录时间：2026-12-05 02:56 JST。
- 平台：hx90，PC Godot 4.6.3 Mono；客户端与服务端基线 Zircon `7e84b360`；客户端为默认 EI/legacy UI。
- 环境：只操作 QaDecB；未学技能、未改设置或数据库。

## 结果

| 用例项 | 结果 | 实际 |
|---|---|---|
| `E` 打开技能书 | PASS | 日志 `[MagicLegacy] toggle-key=E ctrl=False`，书本式窗口打开。见[技能书](screenshots/magic-open.png)。 |
| 左侧分类页签切换 | PASS | 依次点击竖排页签，客户端日志连续记录 `[MagicLegacy] SelectSchool Fire` → `Ice` → `Lightning`，并各自 `category=<school> count=0 page=1/1`（角色尚未学技能，故条目为 0）。见[页签画面](screenshots/magic-tabs.png)。 |
| 技能条目/绑定/施放 | BLOCKED | `count=0`：角色未持有任何已学技能，无条目可绑定或施放。 |

## 说明

页签为书本左缘竖排（窗口左缘 x≈356，图标 x≈373，y 从约 28 起、步进约 27），与源码 `MagicDialog.UpdateTabLayout()` 的 60×25 页签网格在 legacy 皮肤下被重排为竖排一致。判据使用客户端既有诊断日志，不依赖视觉识别。

## 范围与隐私

截图只含技能书与标准 HUD；无角色名、凭据、私人聊天。测试后按 `E` 关闭。

## 下一步

M13 剩余：窗口置顶/滚动穿点、分辨率适配、音频输出与设置持久化。技能绑定与施放需先学技能（依赖 M02/M03 资源与等级），当前不可测。