# 测试报告 · Zircon / 本地 Pi 批次执行可行性 / 2026-12-21

- 执行日期和时区：2026-12-21 UTC
- 客户端与服务端源码 SHA：`aee415ae3379`（PVE 与 grok-bot 测试 worktree 一致；未启动游戏客户端或服务端）
- 平台、版本、测试模式和数据类型：Debian 13 云端 worker；Pi 1.10.0，Tuzi provider；.NET SDK 10.0.401；隔离 worktree、纯自动化临时测试数据
- 对应计划：[Issue #247 本地 Pi 批次执行计划](../../plans/zircon/issue-247-local-pi-batch-runner.md)
- 本次结论：**Pi 执行可行，三个独立自动化检查均通过。持久化调度、自动回调、重试及连续 10 个覆盖批次尚未实现。**

| 用例 | 类型 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|---|
| B01 SinglePlayerDevChecks | 自动化 | Pi 在干净 detached worktree 运行 Release 检查 | 检查通过，不操作运行中存档 | exit 0；Pi 报告 MirDB 往返和初始化检查通过 | PASS | grok-bot Pi 执行返回摘要；无公开原始日志 |
| B02 GroundLootChecks | 自动化 | 同一 worktree 运行 Release 检查 | 检查通过 | exit 0；分组、标签、选择、特效和分配检查通过 | PASS | Pi 执行返回摘要；全部通过 |
| B03 HandheldActionsChecks | 自动化 | 同一 worktree 运行 Release 检查 | 检查通过 | exit 0；16 项检查通过 | PASS | Pi 执行返回摘要 |
| B04 Tailnet callback | 自动化 | grok-bot Pi 重跑 B01 后把固定结果 POST 到 PVE 仅绑定 Tailscale 地址的临时接收器 | PVE 接收并校验 batch ID、状态和退出码 | HTTP 202；PVE 临时结果内容核验通过，监听器随后关闭 | PASS（一次性回调验证） | 未保留 token 或访问日志 |
| B05 持久化调度与幂等回调 | 静态 | 检查原型实现 | 本地能派发、远端能回传、状态幂等落盘 | 本轮尚未实现 | BLOCKED | 下一阶段实现 |

## 隔离与执行说明

- grok-bot 原 `/workspace/zircon` 主工作树有大量既存修改/删除。本轮没有改动或清理它。
- 在 `/workspace/zircon-qa-worktrees/issue247-pilot-20261221` 从上述源码 SHA 新建干净 worktree；执行后 `git status` 仍干净。
- 执行由云机 Pi agent 发起，provider/model 固定为 Tuzi；没有调用 Grok 云端 Agent。
- 检查项目按仓库说明使用隔离的临时数据；未启动游戏服务、未读取或修改正式数据库、未使用账号登录。
- Pi → PVE callback 已用一次性临时接收器实测：仅绑定 PVE Tailscale 地址，按来源 tailnet IP 和固定 JSON schema 检查；grok-bot 发 POST 后收到 HTTP 202，PVE 落盘后核对 batch ID/status/exit code。接收器与临时结果已关闭并删除。该实验没有 bearer token 和持久化状态库，不能当作生产安全设计。
- 第一轮 Pi 命令的 SSH 返回等待超时；确认进程仍在执行后，通过远端只读状态核实产物，再用独立日志/退出码文件重跑并取回完整结果。最终记录的是三项检查结果；临时日志已删除。

## 问题、阻塞和复测

1. 原 SVC grok-wake webhook 触发云端自动化，不适用于本任务；继续使用会违反 Pi 执行约束。
2. 本轮 Pi 启动与 callback 都由操作员人工触发；尚非本地调度器自动派发，未实现远端自动领取、生产认证、幂等回调和恢复。
3. 本轮三个测试各自通过，但覆盖面不能代表 Issue #247 所要求的游戏全方位测试；需要先盘点项目测试结构和实测耗时，再划分功能批次。
4. 下一步实现固定 manifest 的持久化队列、Pi worker 领取/执行、幂等回传和有限重试；随后连续跑至少十个范围明确的批次。
