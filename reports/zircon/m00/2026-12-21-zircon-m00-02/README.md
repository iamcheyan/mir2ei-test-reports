# Zircon M00-02：核对专用源码 worktree 和构建版本

- 日期：2026-12-21（Asia/Tokyo）
- 范围：仅核对本轮专用源码 worktree、源码提交和服务端/客户端构建入口。
- 状态：**BLOCKED**
- 平台/UI：grok-bot 工作机，Debian shell；本原子点未启动 UI。
- 测试数据类型：只读源码 worktree 元数据；未读取或写入用户数据库、账号或凭据。

## 前置检查

已读取仓库 `AGENTS.md`、`/workspace/zircon/goal-list/00-总则.md` 和 M00 模块卡，并调用固化入口 `scripts/zircon-readiness.sh`。

readiness 结果为 `verdict=ready`：无 HOLD，授权文件可读，隔离源码与只读 System.db 路径可读，配置的 loopback 端口为 `127.0.0.1:17000`。前置 M00-01 报告在 handoff 分支中为 PASS。

## 操作与证据

1. 核对目标 worktree：`/workspace/zircon-qa-worktrees/m00-route-20261220`。
2. 操作前 `git status --short --branch` 显示 worktree 干净；源码提交为 `88c95f58872c4064e630c41fc12b2051925fe6f3`。
3. 按模块卡要求在该 worktree 执行：
   - `dotnet build ServerCore/ServerCore.csproj --no-restore -v:minimal`
   - `dotnet build GodotClient/ZirconClient.csproj --no-restore -v:minimal`
4. 两项命令均因当前工作机不存在 `dotnet` 可执行文件而返回 `127`；PATH 及 `/usr`、`/opt`、`/home` 下未找到可执行 `dotnet`。
5. 未启动 ServerCore、GodotClient 或任何测试进程；未访问正式服务、正式 Users.db/System.db，也未修改源码。

## 预期与实际

| 检查项 | 预期 | 实际 | 状态 |
|---|---|---|---|
| 专用 worktree 与版本 | worktree 可核对且干净，记录源码 SHA | 干净；`88c95f58872c4064e630c41fc12b2051925fe6f3` | PASS |
| ServerCore 构建 | 0 errors | 缺少 `dotnet`，命令返回 127，未构建 | BLOCKED |
| GodotClient 构建 | 0 errors | 缺少 `dotnet`，命令返回 127，未构建 | BLOCKED |

## 结论

无法证明两项构建通过，故本原子点不能判 passed。阻塞原因是工作机缺少 .NET SDK/`dotnet`；补齐构建工具后应在同一专用 worktree 重跑两条命令，并保留新的运行目录报告。未产生公开截图或可提交的原始日志；构建失败摘要已在本报告中脱敏记录。
