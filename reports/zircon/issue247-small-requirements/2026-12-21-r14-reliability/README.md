# Issue #247 R14：callback、推送失败与 worker 重启恢复

- 日期和时区：2026-12-21 JST（测试命令执行于本机 PVE）
- 客户端/服务端源码提交：`aee415ae3379`（既有 Zircon 测试 worktree；本轮未启动游戏客户端或服务端）
- 调度器提交：`5126714`；故障注入测试补充提交：`e62f624`
- 平台和模式：PVE Debian 13；本地 broker + 合成 worker HTTP 闭环；Pi 执行路径使用合成临时 worktree
- 测试数据类型：合成批次、临时 SQLite、临时 token/outbox、临时 Git worktree；未读取正式数据库、账号或生产服务
- 计划：[Issue #247 小需求拆分](../../../plans/zircon/issue-247-small-requirements.md)
- 状态：**本地可靠性 PASS；真实 grok-bot 云端 E2E BLOCKED**

## 开始前状态核对

- 当前分支：`handoff/hx90-20261212`，开始时工作树干净，未重复派发 R10。
- PVE SQLite 中既有 10 个候选批次均为 `done`；没有 `pending`、`running`、`stalled` 或 `failed` 批次。
- 既有 R10 报告仍是 BLOCKED，原因是之前的 grok-bot SSH/Pi 轮次超时；没有可核验的远端 commit 或 push 回执。
- 本轮核对时 grok-bot 主机仍离线，SSH 在 TCP 建连前超时。因此没有重派 R10，也没有派 R11–R13。
- PVE 的 `zircon-batch-broker.service` 已用本次代码重启并保持 active；没有启用 Zircon/grok 30 分钟自动唤醒 timer。

## 实现内容

1. **callback 丢失与推送失败**：worker 在发送前把结果原子写入权限为 0600 的 outbox；网络失败时保留文件，重启后先重发 outbox，不领取新批次。`--once` 在结果未被 broker 接收时返回 75。
2. **睡眠/断线恢复**：broker 的 SQLite 状态持续保存；worker lease 过期后进入 callback grace window，保留原 attempt ID，允许恢复后的迟到 callback 完成原批次。
3. **幂等与竞态**：callback 以 attempt ID 和结果哈希幂等；旧 attempt 与新 claim 发生竞态时，条件事务拒绝旧结果覆盖新状态。
4. **超时与有限重试**：Pi 超时写入退出码 124，由 broker 按 `max_attempts` 重新排队，达到上限后变为 `failed`；显式 `retry` 会清除旧 attempt ID 并增加一次预算。
5. **真实命令证据**：Pi 必须通过 Bash 执行生成的 allowlist wrapper；wrapper 写出机器可读的命令退出码。broker 不再从 Pi 的自然语言 `PASS`、`build succeeded` 或自报 exit code 推断成功。
6. **重启恢复与 schema 迁移**：旧 SQLite 自动增加 `claim_after` 字段，不丢失原有批次；broker 重启时恢复过期 lease 并重新加载兼容 manifest。

## 验证结果

| 用例 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|
| callback 丢失后 outbox 保留 | 推送失败不丢结果 | 注入推送失败，文件保留；下一次成功推送后删除 | PASS | `test_outbox_survives_push_failure_and_is_removed_after_retry` |
| `--once` 推送失败 | 返回非零且不误报成功 | 返回 75，outbox 保留 | PASS | `test_worker_once_returns_75_and_keeps_outbox_when_push_fails` |
| lease 过期后的迟到 callback | 不重复执行，原 attempt 可完成 | grace window 内迟到 callback 将状态置为 done，重复 callback 不重复计数 | PASS | `test_expired_lease_waits_for_late_callback_then_recovers` |
| callback 与新 claim 竞态 | 旧结果不能覆盖新 attempt | 旧 attempt 被 `StaleAttempt` 拒绝 | PASS | `test_expired_attempt_cannot_overwrite_new_attempt` |
| Pi 超时和有限重试 | 记录 124，并按预算重试 | 第一次超时写入 124，状态回到 pending；既有失败状态机验证第二次后终止 | PASS | `test_worker_timeout_posts_result_and_requeues_with_finite_budget`、`test_failed_attempt_requeued_then_terminal` |
| Pi 命令真实性 | 不凭自然语言认定成功 | 缺少 wrapper 的机器证据时直接拒绝 | PASS | `test_pi_success_requires_machine_readable_evidence` |
| broker-worker HTTP 闭环 | claim → Pi wrapper → authenticated callback → SQLite | 合成临时 worktree 运行 17 项测试中的真实 HTTP 闭环，最终状态 done，outbox 清空 | PASS | `test_worker_broker_end_to_end_with_machine_evidence` |
| 真实 grok-bot Pi/游戏批次 | 在云机隔离 worktree 执行并提交脱敏报告 | 云机离线，SSH TCP 建连前超时；没有把超时当成 PASS | BLOCKED | 机器状态核对；保留既有 R10 BLOCKED 报告 |

执行命令：

```text
python3 scripts/test_zircon_batch_runner.py
# 17 tests in 1.577s, OK
systemd-analyze verify systemd/zircon-batch-broker.service systemd/zircon-batch-worker.service
# exit 0
```

## 限制与后续

- 本报告验证的是调度器可靠性，不是游戏行为测试；没有把 Release build gate 当作游戏行为证据。R11 登录、R12 地图/贴图、R13 战斗/掉落仍不能标记 PASS。
- 本地闭环使用合成 worker/Pi 进程和临时 worktree，证明 broker、outbox、callback 和 SQLite 状态机；它不能替代真实 grok-bot Pi、真实隔离 Zircon worktree 或游戏画面证据。
- 真实云端验证需要 grok-bot 恢复在线。恢复后仍应只派一个小需求，核对远端分支、commit、脱敏报告、push 回执和 worktree 状态，再决定是否继续。
