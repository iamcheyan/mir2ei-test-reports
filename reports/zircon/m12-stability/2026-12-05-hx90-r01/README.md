# M12 昼夜广播频率观察（BUG-001）

- 记录时间：2026-12-05 03:07 JST。
- 平台：hx90，PC Godot 4.6.3 Mono；客户端与服务端基线 Zircon `7e84b360`。
- 环境：复用当前 loopback 服务（`127.0.0.1:7000`）与 QaDecA/B/C；未重启、未改配置。

## 结果

| 观察项 | 结果 | 实际 |
|---|---|---|
| 昼夜状态广播频率 | BUG（P2） | 客户端空闲时仍持续收到 `[Net] 入队: DayChanged`；5 秒新增 5 条（约 1 次/秒）。三端各累计 16,072 条（同一时刻测量）。 |

## 根因（源码）

- `ServerLibrary/Envir/SEnvir.cs:1579`：主循环每轮**无条件**调用 `CalculateLights()`。
- `:1950-1991`：`CalculateLights()` 用真实时间算出 `gameMinutes` 与浮点插值光照 `newLightLevel`。
- `:370-380`：`DayTime` setter 仅在值变化时离开，但浮点插值几乎每轮都产生微小差异，于是每次都 `Broadcast(new S.DayChanged)`。

## 影响

- 全服每秒一次广播 × 在线连接数；在 M12 并发长稳场景会持续放大消息量与日志体积（本次三端各 1.6 万条）。
- 玩家侧表现为聊天/系统消息区被系统行刷屏（先前被误认为"观察者状态面板"）。

## 建议修复（未执行）

按 `TimeOfDay` 边界或光照变化阈值节流，例如仅当 `newTimeOfDay != TimeOfDay` 或 `|newLightLevel - _DayTime| >= 1/64f` 时广播。

## 范围与隐私

报告仅含计数与源码位置；未公开原始日志内容、账号或数据库。修复与复测未执行（本轮只做测试）。