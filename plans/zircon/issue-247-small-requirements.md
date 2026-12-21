# Issue #247：按小需求连续派发 Zircon 测试

## 已验证的基础能力

- PVE broker：SQLite 持久状态、Tailscale-only 监听、固定 peer IP、随机 Bearer token、租约、有限重试、过期恢复、重复 callback 幂等。
- grok-bot worker：Pi 1.10.0、Tuzi `gpt-6.1-terra`、固定源码 SHA、干净隔离 worktree、allowlist 命令。
- 已完成 10 个候选批次：3 个隔离行为检查和 7 个 Release 编译门禁。编译门禁只证明编译，不能替代游戏内行为测试。

## 后续小需求队列

每个小需求只做一个功能范围，目标执行时间 5–10 分钟。执行前先创建独立报告目录；执行者必须回传源码 SHA、实际命令、退出码、摘要和 worktree 状态。若产生代码或测试文件，必须在独立分支提交并推送；若只产生测试结果，则提交脱敏报告和结果文件。PVE 收到并核对结果后，才派下一个需求。

| ID | 小需求 | 执行范围 | 验收条件 | 状态 |
|---|---|---|---|---|
| R01 | 本地调度闭环 | claim → Pi → authenticated callback → SQLite | 状态从 pending 到 done，重复回调不重复计数 | PASS |
| R02 | 单机数据与单人逻辑 | `SinglePlayerDevChecks` | 临时数据、MirDB round-trip、exit 0 | PASS |
| R03 | 地面掉落逻辑 | `GroundLootChecks` | 分组、标签、选择、特效、分配通过 | PASS |
| R04 | 掌机输入动作 | `HandheldActionsChecks` | 16 项检查通过 | PASS |
| R05 | 服务端核心构建 | `ServerCore/ServerCore.csproj` | Release build 0 errors | PASS |
| R06 | 服务端库构建 | `ServerLibrary/ServerLibrary.csproj` | Release build 0 errors | PASS |
| R07 | 客户端与 Godot 构建 | `Client`、`GodotClient` | Windows targeting 下 Release build 通过 | PASS |
| R08 | 渲染核心与缓存编译 | `RenderingCore`、`RenderingCacheChecks` | Release build 通过；记录 warning/error | PASS |
| R09 | 标签渲染编译门禁 | `LabelRenderingChecks` | Release build 通过；Windows/DX11 执行另列 | PASS |
| R10 | 真实服务启动隔离检查 | 临时目录、loopback、临时数据库；禁止现有 Debug/Users.db | 能证明监听地址、工作目录、数据库路径均隔离；失败则 BLOCKED | BLOCKED（2026-12-21 r01，云机轮次无回执） |
| R11 | 本地登录到进游戏 | 仅使用隔离测试账号和本地 loopback 服务 | 完整登录并进入游戏；不能只看 build/log | NEXT |
| R12 | 地图/贴图行为验证 | 一个明确地图或渲染场景 | 游戏内画面或独立离线对照，记录场景和证据 | NEXT |
| R13 | 战斗/掉落一个窄场景 | 一个可重复的战斗或掉落规则 | 输入、预期、实际、结果可复现 | NEXT |
| R14 | callback/推送故障恢复 | 模拟 callback 丢失、push 失败、worker 重启 | 不重复执行已完成批次；stalled 能有限重试 | 本地 PASS；真实云机 E2E BLOCKED |
| R15 | 汇总运行 | 只汇总已完成独立报告 | 生成总索引，明确行为测试、编译门禁和 BLOCKED | NEXT |

## 派发协议

1. PVE 只派一个 `NEXT` 小需求。
2. grok-bot Pi 在同一个活跃执行轮次内完成拉取、测试、报告和提交；不能用 `nohup` 把测试放到 turn 结束后继续。
3. 结果推送到 `results/issue247/<requirement-id>-<run-id>`，回传 commit SHA、分支、报告路径和测试摘要。
4. PVE 验证分支可读、commit SHA、报告字段和结果状态，再把下一个需求发给 Pi。
5. 任何依赖真实账号、运行服务、正式数据库或无法证明隔离的数据，直接标记 BLOCKED，不改用生产对象凑结果。

## 当前下一项

恢复 grok-bot 在线后，先重试同一个 R10；它只负责证明服务启动和测试数据隔离，不同时测试登录、地图、战斗或渲染。取得可读报告、commit 和 push 回执后，再派 R11。R14 的本地可靠性实现已验证，但不能替代真实云机 E2E。
