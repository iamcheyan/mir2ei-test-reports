# 测试报告 · Zircon / 本地 Pi 批次执行可行性 / 2026-12-21

- 执行日期和时区：2026-12-21 UTC
- 客户端与服务端源码 SHA：`aee415ae3379`（PVE 与 grok-bot 测试 worktree 一致；未启动游戏客户端或服务端）
- 平台、版本、测试模式和数据类型：Debian 13 云端 worker；Pi 1.10.0，Tuzi provider；.NET SDK 10.0.401；隔离 worktree、纯自动化临时测试数据
- 对应计划：[Issue #247 本地 Pi 批次执行计划](../../plans/zircon/issue-247-local-pi-batch-runner.md)
- 本次结论：**Pi 执行可行，三个独立自动化检查均通过。批次 broker/worker 原型的 8 项单元检查通过；持续服务部署、真实自动领取和 10 项执行尚待 grok-bot 在线。**

| 用例 | 类型 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|---|
| B01 SinglePlayerDevChecks | 自动化 | Pi 在干净 detached worktree 运行 Release 检查 | 检查通过，不操作运行中存档 | exit 0；Pi 报告 MirDB 往返和初始化检查通过 | PASS | grok-bot Pi 执行返回摘要；无公开原始日志 |
| B02 GroundLootChecks | 自动化 | 同一 worktree 运行 Release 检查 | 检查通过 | exit 0；分组、标签、选择、特效和分配检查通过 | PASS | Pi 执行返回摘要；全部通过 |
| B03 HandheldActionsChecks | 自动化 | 同一 worktree 运行 Release 检查 | 检查通过 | exit 0；16 项检查通过 | PASS | Pi 执行返回摘要 |
| B04 Tailnet callback | 自动化 | grok-bot Pi 重跑 B01 后把固定结果 POST 到 PVE 仅绑定 Tailscale 地址的临时接收器 | PVE 接收并校验 batch ID、状态和退出码 | HTTP 202；PVE 临时结果内容核验通过，监听器随后关闭 | PASS（一次性回调验证） | 未保留 token 或访问日志 |
| B05 Broker 状态机/API 单测 | 自动化 | 在 PVE 临时 SQLite DB 上运行 `python3 scripts/test_zircon_batch_runner.py` | 检查 allowlist、领取、重试、租约、重复回调、错误授权和私有 token 权限 | 9 项通过，耗时约 0.5 秒 | PASS（本地模拟） | 不包含真实云机执行 |
| B06 broker/worker 部署及自动领取 | 端到端 | grok-bot 离线时停止部署 | 生产 worker 自动领取并派发下批 | 已部署 PVE broker；Pi worker 第一次领取了 `client-build`，因原型的 `dotnet build --project` 参数形状错误而失败并进入 1 次重试。修复后重跑待核验 | IN_PROGRESS | 故障被状态机持久化，待 worker 重连后验证重试 |

当前 manifest 有 10 个**候选验证项**：3 个现有自动测试可执行程序、5 个组件编译门禁、2 个 Windows 渲染检查的编译门禁。编译门禁只证明能编译，不等同于运行测试；两个渲染检查还需要 Windows/DX11 才能执行。候选清单不是十个已成功的行为测试批次。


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
5. 本轮仍未完成整套 Issue #247。grok-bot 于 2026-12-21 06:21 UTC 后离线，SSH 网络层超时；当前 SVC webhook 会启动云端自动化，不符合 Pi-only 约束。等待云机通过不触发 Grok Agent 的方式上线后，才能部署 broker/worker、跑 manifest 的十项候选并核实最终覆盖数。
