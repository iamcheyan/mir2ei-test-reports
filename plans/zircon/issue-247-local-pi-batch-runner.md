# Zircon 本地调度与 Pi 云端批次测试设计

## 目标

由 PVE 持久化并顺序调度 Zircon 测试批次；每个批次在 Grok Bot 云机的隔离 worktree 中由本机 **Pi agent** 执行。不得把测试任务交给 Grok 云端 Agent，以控制 Grok API 额度。批次完成后持久化结果并由本地调度器决定下一步。

## 已验证的执行路径

- 云机 Pi 可用，运行版本 1.10.0；Pi 通过 `pi --print` 非交互执行任务。
- Pi 的 provider/model 显式固定为当前 Tuzi 配置，不用 Grok 模型。
- 源码使用独立 Git worktree；测试路径不触碰云机上原有带修改的主 worktree。
- .NET SDK 从云机现有的 `/workspace/zircon-tools/dotnet/dotnet` 使用。
- 第一阶段仅允许运行源码内声明为隔离、无需实时服务的检查项目。Goal-list M00–M16 等需要服务、账号或数据库的目标不能从这个通用执行器启动。
- 现有 SVC grok-wake webhook 会触发云端自动化，不能作为 Pi 测试执行器或任务派发端。

## 批次与状态

批次 manifest 使用固定 ID、固定检查项目、源码 SHA 和超时。执行器拒绝任意 shell 命令；输入只选 manifest 中的预定义检查。

状态：`pending → running → done | failed | stalled`。每次尝试分配唯一 attempt ID，记录开始/结束时间、Pi 进程退出码、测试进程退出码、结果摘要和源码 SHA。仅允许一个批次运行；重复回传按 attempt ID 幂等处理。租约过期后先保留原 attempt ID 进入 callback grace window，给 worker 的持久 outbox 留出补交时间；窗口后才允许新的有限重试。源码 SHA 改变时旧队列暂停，避免混跑不同代码版本。

## 通信方案

首选 PVE 本地持久队列 + Tailnet 内受限的 worker poll/callback：端点只绑定 PVE 的 Tailscale 地址，TLS/认证使用受保护的随机 token，worker 只能领取一个固定 manifest 项并回传受长度限制的摘要。拒绝任意路径、命令、URL、仓库和 payload 扩权。若 tailnet ACL 不允许此流量，退回通过结果分支轮询，而不改用 Grok 云端 Agent。

2026-12-21 已用临时接收器验证一次从 grok-bot Pi 到 PVE 的 Tailnet HTTP POST，接收端只绑定 PVE Tailscale 地址、按来源 tailnet IP 和固定 JSON schema 校验；返回 202 并落盘一条测试结果。该验证用于证明网络可达和回传形状，**不等于生产级认证**；正式端点必须加随机 bearer token、幂等状态库和 ACL 校验。

网络服务上线前，必须核实实际监听地址、ACL、认证、重放/重复请求处理和日志脱敏。token 不写进仓库，不放在命令行参数或日志中。

## 分阶段交付

1. **MVP**：三个现有纯自动化检查独立排队，由 Pi 在干净 worktree 顺序执行，持久化每批状态并回传结果；确认重复 callback 不重复计数。
2. **可靠性**：超时、有限重试、进程中断恢复、结果校验和运行日志脱敏。
3. **范围扩充**：先研究测试结构和时长，再按功能分成 5–10 分钟批次。需要真实服务、游戏客户端或测试账号的批次单独制定隔离计划，并符合 Zircon 的 `AGENTS.md`。
4. **无人值守验收**：连续成功至少 10 个有明确覆盖范围的批次；每批存档报告和可复核证据。相同命令重复十次不算十个覆盖批次。

在 `scripts/zircon_batch_runner.py` 已实现 SQLite 持久队列、固定任务 allowlist、有限重试、超时租约和 callback grace、bearer token 校验、来源 Tailnet 地址限制、条件事务幂等、worker 持久 outbox、callback 失败重投、重启恢复及 Pi-only worker。Pi 必须通过生成的 Bash wrapper 写出机器可读的真实命令退出码，不能用自然语言 PASS 代替命令证据。`scripts/test_zircon_batch_runner.py` 现有 15 项状态机、输入/API、outbox 和 broker-worker HTTP 端到端检查均通过。manifest 有十个候选槽位：现有三项隔离测试，加七个不同组件的 Release build gate；构建不应冒充游戏行为测试。目前代码和本地端到端模拟已验证，grok-bot 云机仍需在线才能验证真实 Pi/游戏批次。

## 当前已知限制

Pi 已在干净隔离 worktree 通过三项现有自动检查，并在一次临时 Tailnet-only HTTP 试验中把固定批次结果 POST 回 PVE，收到 202。当前代码补齐了 callback 丢失、worker 断线/重启、推送失败、租约竞态和 Pi 机器证据校验；15 项本地测试包含真实 HTTP broker-worker 闭环。持久 systemd 模板仍未安装启用，且本轮无法对离线的 grok-bot 云机做新的真实游戏行为验证。
