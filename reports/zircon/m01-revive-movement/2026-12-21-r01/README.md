# 测试报告 · Zircon / M01 / 本地复活后移动恢复 r01

- 执行日期和时区：2026-12-21 JST
- 源码提交：`c52218b251a1a065484a06233c9823e0fbd47cc7`
- 源码分支：`qa/m01-resume-20261220`
- 客户端：Godot 4.6.3 Mono，PC 默认 EI 复古 UI；普通 QaAlpha
- 服务端：本机独立 loopback ServerCore；独立运行目录、复制的 System.db 和 disposable Users.db
- 范围：修复复活回包后本地角色仍不可移动的问题；不代表 M01 完成，也不关闭第二枚六面神石测试

## 结果

| 用例 | 结果 | 说明 |
|---|---|---|
| 修复前 dead 快照复现 | FAIL（BUG-026） | 普通角色进入隔离服后收到本地 `ObjectRevive` 和生命状态更新；EI 世界可见，但方向键没有产生本地玩家移动回包。离线代码核对发现移动门控依赖 `_player.Dead`，而复活处理只清理世界对象/远端玩家状态。 |
| 修复后原路径复测 | PASS（BUG-026 FIXED_VERIFIED） | 在同一类型的 dead disposable 快照、普通账号和默认 EI UI 下，复活回包后单枚 `Up` 产生 `DataObjectLocation`/`ObjectMove`。 |
| 健康状态普通移动对照 | PASS（窄范围） | 健康快照 `HP=52/52`、轻载状态下，普通 EI 单键移动产生服务端确认的移动事件；用于区分键盘/显示环境故障与复活状态门控。 |

## 根因与修复

`GameScene.OnObjectRevive` 先前只更新 `_objects` 与 `_otherPlayers`，没有清理本地 `_player.Dead`。`CanPlayerMove()` 因而拒绝后续移动，即使服务端已发出复活和生命更新。

修复在本地玩家对象 ID 匹配时将 `_player.Dead` 置为 `false`，并同步复活包位置。GodotClient 使用 `--no-restore --no-incremental` 构建成功，`0 Error(s)`。临时 `MoveGate` 诊断只用于定位门控，复测后已移除，没有进入提交代码。

BUG-026 已在源码台账标为 `FIXED_VERIFIED`。公开版不附原始截图、客户端/服务端日志、数据库、账号标识或内部连接细节；完整原始证据仅保留在隔离执行环境。

## 隔离与边界

测试期间服务仅绑定 loopback，运行目录、数据库、客户端数据目录与显示器均为本轮独占；测试后服务监听、客户端和 Xvfb 均已停止。未使用远端/正式服务、GM 命令、协议注入或手工修改数据库。

M01 仍为 `IN_PROGRESS`。第二枚六面神石的真实 EI 取消/收费传送流程尚未复测完成；本报告不把未触达 NPC 的尝试记为通过，也不修改原模块统计。
