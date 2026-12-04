# M13 腰带窗口（Z）复测

- 记录时间：2026-12-05 02:48 JST。
- 平台：hx90，PC Godot 4.6.3 Mono；客户端与服务端基线 Zircon `7e84b360`；客户端为默认 EI/legacy UI。
- 环境：只操作 QaDecB；未改物品或设置，客户端保持运行。

## 结果

| 用例项 | 结果 | 实际 |
|---|---|---|
| `Z` 打开/关闭腰带窗口 | PASS | 客户端日志给出权威切换记录：`[LegacyBelt] toggle -> visible=True loc=(277, 434) size=(248, 46)`，再按一次为 `visible=False`。窗口 248×46、6 个可见槽，全部为空。见[全屏](screenshots/belt-open.png)与[按窗口矩形裁剪](screenshots/belt-crop.png)。 |

## 更正说明

上一轮 M13 r08 把 `Z` 记为 BLOCKED（"被任务日志遮挡，无法确认"）。本轮在干净状态下重测，并用客户端既有诊断日志 `[LegacyBelt] toggle` 作为判据，确认切换生效；窗口高度仅 46px，视觉模型此前未识别出来。结论改为 PASS。

## 范围与隐私

截图只含腰带窗口与标准 HUD；无角色名、凭据、私人聊天。窗口测试后已关闭（日志 `visible=False`）。

## 下一步

M13 剩余：技能页签切换、窗口置顶/滚动穿点、分辨率适配、音频输出与设置持久化。