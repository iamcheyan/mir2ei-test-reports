# Zircon M01 r31/r32：EI HUD 聊天 Escape 后 V 快捷键修复

- 日期：2026-12-21 JST
- 模块：M01，仅处理 T-04
- 客户端：PC 默认 EI 复古 UI，真实 Godot 4.6.3 mono 客户端
- 源码：`qa/m01-resume-20261220`，修复提交 `d812c607`
- 测试数据：一次性隔离副本，普通 `QaAlpha`
- 公开内容：不包含凭据、数据库、原始日志、内部连接信息或未审查截图；完整证据保留在本机隔离归档

## 结果

| 用例 | 结果 | 说明 |
|---|---|---|
| T-04 聊天输入中的字母 | PASS（窄范围） | 真实点击 EI HUD 输入条并输入 `v`，字符保留在输入条；小地图没有被聊天输入抢走的字母切换。 |
| T-04 Escape 后 V 快捷键 | PASS（窄范围） | 修复后按 Escape 清空聊天输入，再按 `V` 隐藏小地图，再按一次恢复小地图。 |
| T-04 资源与画面 | PASS（环境核验） | EI WIL 资源根正确，LegacyHud 审计通过，地图贴图缺失计数为 0；未出现资源回退造成的异常大块图形。 |

## BUG-028：残留聊天焦点吞掉 V

修复前，Escape 之后 `GuiGetFocusOwner()` 仍返回 HUD 聊天 `LineEdit`，但聊天控件已经没有输入焦点。GameScene 的通用原生文本焦点保护因此在 EI `V` 键分发前返回，`V` 的快捷键动作无法执行。

`GameScene.cs` 现在会识别属于 legacy 聊天窗或主 HUD `ChatTextBox`、但已经失去聊天输入焦点的残留编辑控件，并先释放该焦点。客户端使用 `--no-restore --no-incremental` 构建成功，0 error；同一普通 EI UI 路径复测通过。BUG-028 已标记 `FIXED_VERIFIED`。

M01 当前统计：`PASS 32 / EXPECTED_REJECT 2 / KNOWN_LIMIT 1 / BUG 0 / BLOCKED 4`。T-03 与 T-05 本轮未重复，M01 仍为 `IN_PROGRESS`。
