# M13 设置窗即时开关复测

- 记录时间：2026-12-04 23:26 JST。
- 平台：hx90，PC Godot 4.6.3 Mono；客户端与服务端基线 Zircon `7e84b360`。
- 环境：仅操作 QaDecB 当前客户端；未重启客户端、未改代码、未操作其他账号或数据库。

## 结果

| 用例项 | 结果 | 实际 |
|---|---|---|
| 打开 ConfigDialog | PASS | 普通按键 `O` 打开设置窗。见[设置窗](screenshots/config-open.png)。 |
| 阴影透明效果开关 | PASS（即时） | 原状态 OFF；点击 ON 后 ON 状态高亮；再点击 OFF 后 OFF 恢复。见[ON](screenshots/shadow-on.png)与[恢复 OFF](screenshots/shadow-off-restored.png)。 |
| 设置持久化及其他设置页 | BLOCKED / 未测 | 未修改其他设置，也未重启客户端；因此未验证重启持久化、音量/窗口模式或其它页签。 |

## 隐私与范围

公开截图裁剪到设置窗本身，逐张审核；不含玩家名字、坐标、聊天、QuestTracker 或凭据。OFF 为原始状态，本轮切换后已恢复；B 的设置窗和角色面板已关闭，客户端仍运行。

## 下一步

M13 仍为部分验收；后续按授权验证更多普通控件。重启持久化保持未测，以免打断当前 QA 客户端。