# 测试报告 · Zircon / 本地 Pi 批次执行可行性 / 2026-12-21

- 执行日期和时区：2026-12-21 UTC
- 客户端与服务端源码 SHA：`aee415ae3379`（PVE 与 grok-bot 测试 worktree 一致；未启动游戏客户端或服务端）
- 平台、版本、测试模式和数据类型：Debian 13 云端 worker；Pi 1.10.0，Tuzi provider；.NET SDK 10.0.401；隔离 worktree、纯自动化临时测试数据
- 对应计划：[Issue #247 本地 Pi 批次执行计划](../../plans/zircon/issue-247-local-pi-batch-runner.md)，[小需求拆分计划](../../plans/zircon/issue-247-small-requirements.md)
- 本次结论：**Pi-only worker 已通过 PVE broker 自动领取并完成 10 个候选批次；10 个批次均最终成功，其中 client-build、rendering-core-build、server-core-build 曾失败后按持久化重试机制成功。下一步必须转向真实行为验证，不能把编译门禁当作游戏测试。**

| 用例 | 类型 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|---|
| B01 SinglePlayerDevChecks | 自动化 | Pi 在干净 detached worktree 运行 Release 检查 | 检查通过，不操作运行中存档 | exit 0；Pi 报告 MirDB 往返和初始化检查通过 | PASS | grok-bot Pi 执行返回摘要；无公开原始日志 |
| B02 GroundLootChecks | 自动化 | 同一 worktree 运行 Release 检查 | 检查通过 | exit 0；分组、标签、选择、特效和分配检查通过 | PASS | Pi 执行返回摘要；全部通过 |
| B03 HandheldActionsChecks | 自动化 | 同一 worktree 运行 Release 检查 | 检查通过 | exit 0；16 项检查通过 | PASS | Pi 执行返回摘要 |
| B04 Tailnet callback | 自动化 | grok-bot Pi 重跑 B01 后把固定结果 POST 到 PVE 仅绑定 Tailscale 地址的临时接收器 | PVE 接收并校验 batch ID、状态和退出码 | HTTP 202；PVE 临时结果内容核验通过，监听器随后关闭 | PASS（一次性回调验证） | 未保留 token 或访问日志 |
| B05 Broker 状态机/API 单测 | 自动化 | 在 PVE 临时 SQLite DB 上运行 `python3 scripts/test_zircon_batch_runner.py` | 检查 allowlist、领取、重试、租约、重复回调、错误授权和私有 token 权限 | 9 项通过，耗时约 0.5 秒 | PASS（本地模拟） | 不包含真实云机执行 |
| B06 broker/worker 部署及自动领取 | 端到端 | grok-bot 在线后由 Pi worker 自动领取 | PVE 持久化状态、Pi 执行、认证 callback、自动领取下一项 | 10 个候选批次均完成；10 项最终成功；3 项经历失败后重试成功 | PASS | SQLite 状态和 worker callback 日志；未公开原始日志 |


当前 manifest 的 10 个候选验证项已完成：3 个隔离自动测试、5 个组件编译门禁、2 个 Windows 渲染检查编译门禁。`client-build`、`rendering-core-build`、`server-core-build` 的首次失败被保留，修复命令或环境参数后分别以第 3、3、2 次尝试成功。编译门禁仍只证明编译，不能等同于运行测试；下一阶段按 [小需求拆分计划](../../plans/zircon/issue-247-small-requirements.md) 派 R10 服务启动隔离检查，再派登录、地图渲染和窄场景行为检查。


## 后续拆分

下一轮不再把多个功能混在一个批次：R10 只验证临时目录、loopback 监听、工作目录和数据库隔离；R11 只验证完整登录到进入游戏；R12 只验证一个地图/贴图场景；R13 只验证一个战斗或掉落规则；R14 专门验证 callback、推送失败和 worker 重启恢复。每项单独报告、提交和结果回传，收到上一项的 commit/result 后再派下一项。

- grok-bot 原 `/workspace/zircon` 主工作树有大量既存修改/删除。本轮没有改动或清理它。
- 在 `/workspace/zircon-qa-worktrees/issue247-pilot-20261221` 从上述源码 SHA 新建干净 worktree；执行后 `git status` 仍干净。
- 执行由云机 Pi agent 发起，provider/model 固定为 Tuzi；没有调用 Grok 云端 Agent。
- 检查项目按仓库说明使用隔离的临时数据；未启动游戏服务、未读取或修改正式数据库、未使用账号登录。
- 本轮首次人工 callback 试验仅用于早期可达性验证，没有 bearer token 和持久化状态库，不能当作生产安全设计。随后已部署持久化 broker/worker，真实 10 批次使用 Tailscale peer 校验和 Bearer token；原始日志和 token 不公开。
- grok-bot 曾多次休眠，PVE 用用户明确允许的 SVC webhook 只做唤醒；实际测试仍由 grok-bot 本机 Pi 执行。30 分钟自动 timer 保持关闭。
- 当前 10 个候选批次完成后，功能覆盖仍不足以代表完整游戏测试。下一步按小需求计划逐项派发 R10–R14，要求每项独立报告、commit/result 回传，再继续下一项。

## 当前问题与下一步

1. 10 个候选项已经完成，但其中 7 个是编译门禁，不能冒充游戏行为测试。
2. 当前 worker 已证明自动领取、执行、认证回调、持久化和有限重试；报告/结果推送需要在后续 R10 起按独立分支或脱敏归档逐项固化。
3. R10 先验证服务启动与数据隔离；若无法证明隔离，标记 BLOCKED，不启动正式服务或读取正式数据库。
4. R11–R13 分别做登录、一个地图/渲染场景、一个战斗/掉落窄场景；每个小需求完成后再发下一个。
5. R14 专门验证 callback 丢失、push 失败和 worker 重启，避免把一次成功误当作无人值守可靠性。
