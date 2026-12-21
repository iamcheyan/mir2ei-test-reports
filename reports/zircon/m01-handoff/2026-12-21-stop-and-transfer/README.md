# Zircon M01 交接：暂停本机测试，转移到另一台机器

- 日期：2026-12-21 JST
- 交接状态：按用户 13:23 JST 指令停止后续游戏试玩；不得在本机恢复客户端、ServerCore 或测试 Pi。
- 模块：M01 `IN_PROGRESS`，尚未闭环；不得开始 M02。
- 路由：原测试 Pi 使用 `magpie/group/default`。

## 当前进度

统计为 `PASS 31 / EXPECTED_REJECT 2 / KNOWN_LIMIT 1 / BUG 0 / BLOCKED 4`。T-04 EI HUD 聊天输入焦点修复及 r24/r25 相邻反例已通过；BUG-027 为 `FIXED_VERIFIED`。已完成的 T-01、T-02、T-06 与其它窄范围结果以源码 worktree 中的 `goal-list/reports/M01-report.md` 和 `goal-list/PROGRESS.md` 为准。

仍未闭环的重点：

- T-03 尚缺第二处不同地图连接的真实普通玩家过门、目的地图首帧及落点证据；此前路线受建筑、动态对象或战斗阻挡，均未判传送 BUG。
- T-05 第二枚神石收费分支缺少普通玩家余额前置；不得使用 GM、提权或改库补足。回城卷因缺少当前 NPC 商品数据维持 `KNOWN_LIMIT`。
- 其他四项 BLOCKED 的逐项定义见 M01 报告；本交接不将其改判为完成。

## 代码与报告远端

- 源码分支：`qa/m01-resume-20261220`
- 源码 HEAD / `git ls-remote`：`88c95f58872c4064e630c41fc12b2051925fe6f3`（一致）
- 公开报告发布分支：`qa/m01-overnight-reports-20261221-clean`
- 报告 HEAD / `git ls-remote`：`8bf1c0a287629021e33be25906357ab45dd59887`（交接报告提交前已核验；本报告推送后需再核验新 SHA）
- 两个 worktree 在交接开始时均 clean。已完成提交不得强推覆盖。

## 已修复项

BUG-023–BUG-027 均为 `FIXED_VERIFIED`，包含 EI 自动跑输入冲突、登录参数日志脱敏、小地图 T 尺寸切换、复活后移动门控、HUD 聊天输入框内部尺寸同步。T-04 r24 验证：真实点击输入条并输入后，焦点期间 Up 不移动；Escape 清空释放焦点，之后 Up 产生位置更新。r25 验证焦点内 T 输入字符，Escape 后 T 可恢复 128→256→128 小地图切换。

## 公开报告扫描器

公开报告扫描器的个人标识匹配已修复为 Unicode word-boundary，避免普通 UI 标识子串误报；凭据、令牌、私钥等检查仍启用。回归 4/4 通过。实现位于报告仓库 `tools/privacy_scan.py`，实际 Git hook 已同步。修改前的 hooks/config 备份见本机审计目录。扫描器修复属于报告发布基础设施，不表示 M01 完成。

## 本机停止与恢复边界

原 runner/Pi PID 在 14:04 巡检时已不存在，控制器记录 `exit-code=143`，旧 session 最后更新于 13:24 JST。`python3 /workspace/zircon-qa-control/run-one.py M01 --check` 返回 `Held or completed; no start`、退出码 75。未清理任何 Xvfb 或其他进程，也未启动游戏/测试代理；系统 uptime 与 boot time 无事件日志证明休眠或重启。

## 下一台机器接手点

1. 先阅读 `/workspace/zircon-qa-goal-instructions.md`、`/workspace/zircon-qa-control/diagnose.md`、`/workspace/zircon-qa-goal-state.md`，以及源码分支中的 M01 卡、M01 报告、BUGS 与 PROGRESS。
2. 核验上述两个分支及其远端 SHA，沿用普通玩家、EI 复古 UI、loopback ServerCore、一次性数据库和独立显示/数据目录的隔离规则。
3. 只继续 M01 未闭环用例；优先寻找尚未重复的真实第二地图门可达路径，以及安全合法地取得第二石收费所需普通玩家余额的办法。若无合法余额路径，不执行收费分支；不使用 GM、提权或改数据库。
4. 每项以客户端/服务端事件、截图和持久化读回验收；完成后更新台账和脱敏报告，先扫描，再分别推送到指定源码/clean 报告分支并核验远端 SHA。
5. 只有 M01 完整闭环后才进入 M02；M00–M16 全部真实验收与交付之前不得创建 COMPLETE。

## 本机证据与恢复存档

完整旧 Pi session、控制状态快照、进程快照、监听/socket 快照、末尾日志摘要及三个 worktree 的二进制 diff（均为空）保存在：

`/workspace/zircon-qa-artifacts/goal-longrun/recovery-20261221-1406/`

T-04 关键隔离证据仍在：

- r24：`/workspace/zircon-qa-artifacts/goal-longrun/m01-t04-chat-focus-r24-20261221-124930/`
- r25：`/workspace/zircon-qa-artifacts/goal-longrun/m01-t04-chat-focus-r25-20261221-130239/`

完整原始日志和数据库仅留在本机隔离证据目录，不包含在本公开报告中。
