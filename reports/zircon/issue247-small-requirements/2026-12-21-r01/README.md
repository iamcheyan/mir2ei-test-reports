# Issue #247 R10：服务启动与测试数据隔离

- 日期和时区：2026-12-21 UTC
- 执行者：grok-bot 本机 Pi，Tuzi `gpt-6.1-terra`
- 源码 SHA：`aee415ae3379`
- 隔离 worktree：云端既有 clean detached worktree
- 计划：[Issue #247 小需求拆分](../../../plans/zircon/issue-247-small-requirements.md)
- 状态：**BLOCKED**

## 目标

只验证服务启动前后的工作目录、监听地址和数据库路径是否能保持在临时隔离范围内。不启动现有 `Debug/ServerCore`、`login_game.sh`、远程测试服，不读取正式 `Users.db` 或 `System.db`。

## 派发步骤

PVE 唤醒 grok-bot 后，向 Pi 发送了 R10 单需求提示，要求：

1. 先读取 Zircon `AGENTS.md`；
2. 只使用隔离 worktree 和 `/tmp`；
3. 最多运行一个不超过 10 分钟的窄检查；
4. 将脱敏结果写入独立报告；
5. 在 `results/issue247/R10-service-isolation` 分支提交并推送；
6. 回传分支、commit、状态和 push 状态。

## 实际结果

Pi 执行轮次没有返回结果。SSH 调用在等待阶段超时，后续只读状态调用也因远端 SSH 会话卡住而超时。远端没有可核验的 R10 报告、commit SHA 或 push 回执，因此不能判断测试通过，也不能继续派 R11。

## 处理

- 没有重复启动 R10，避免产生并发测试或重复提交。
- 没有把超时当作 PASS。
- 原有 10 个候选批次的成功结果保持有效；本报告只记录 R10 的一次阻塞尝试。
- 下一步：待 grok-bot SSH 和 Pi 执行恢复后，重试同一个 R10；取得可读报告、commit 和 push 回执后，再派 R11 登录流程。
