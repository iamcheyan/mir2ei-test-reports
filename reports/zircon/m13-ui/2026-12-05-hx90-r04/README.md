# M13 背景音乐音量滑块拖动复测

- 记录时间：2026-12-05 00:38 JST。
- 平台：hx90，PC Godot 4.6.3 Mono；客户端与服务端基线 Zircon `7e84b360`。
- 环境：仅操作 QaDecB 当前客户端；未重启、未改代码或数据库。前轮：[设置窗即时开关 r02](../2026-12-05-hx90-r02/README.md)。

## 结果

| 用例项 | 结果 | 实际 |
|---|---|---|
| BGM 音量滑块拖动与恢复 | PASS（UI 状态） | BGM 保持 ON；滑块由初始靠右位置拖向左侧后，再拖回靠右位置。见[初始](screenshots/bgm-slider-before.png)、[拖动后](screenshots/bgm-slider-lowered.png)、[恢复后](screenshots/bgm-slider-restored.png)。 |
| 音频输出与数值持久化 | BLOCKED / 未测 | 本轮只核对滑块位置，没有听音/测 SoundPlayback，也没有重启客户端验证持久化。 |

## 隐私与范围

截图裁剪到设置窗并逐张审核；不含角色名称、坐标、聊天或凭据。BGM 开关保持 ON，滑块已恢复到靠右的初始位置；设置窗随后关闭。

## 下一步

M13 仍为部分验收；其他设置页、数值读回、实际音频输出和重启持久化待测。