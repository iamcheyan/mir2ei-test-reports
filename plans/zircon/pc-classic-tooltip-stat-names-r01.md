# 测试计划 · Zircon / PC 物品提示 / StatDescription 属性名 r01

- 目标与范围：本地化当前只读 `System.db` 中由 `Stats.GetDisplay` 生成的物品属性行，覆盖普通装备/消耗品、镶嵌宝石行、套装属性行、元素/法术分组，以及属性专属静态短语和时间单位。按 `ItemInfo.Stats` 与套装统计中实际出现的 `Stat` 建立映射；当前 System.db 无 `ItemType.SocketGem` 定义，宝石行以纯内存 `Stats`/`AddedStats` fixture 验证共享 tooltip localizer。中文模式翻译固定英文文字并保留数值、区间、百分比和命令标识；英语返回原始 `Stats.GetDisplay` 输出。`ItemInfo.Description` 与 `SetInfo.SetName` 自由文本另行审计。
- 对应源码或分支：`fix/npc-dialog-layout-20261202`；客户端 helper 位于 `GameScene`，由实际 tooltip builder 与 `UITestScene --ui-audit` 共用；不改共享 `LibraryCore.Stats.GetDisplay` 的服务端语义。
- 测试环境、客户端数量、角色与数据准备：本地 Linux 工作站；一个 Godot 4.6.3 .NET `UITestScene --ui-audit --lang CHINESE` 进程；Xvfb 桌面 1280×960，应用 viewport 800×600。每轮使用全新临时 XDG 配置和只读临时 `Data/System.db` 副本，`MIR3_EI_ROOT` 显式指向副本。只读遍历当前物品/套装定义；宝石属性只在内存 `Stats`/`AddedStats` fixture 中构造；不启动 ServerCore、不登录、不使用用户数据库。
- 执行顺序、分工及前置条件：已从只读 System.db 盘点当前实际出现的 Stat key；实现只在客户端 tooltip 渲染路径生效的标签/固定后缀映射；扩展 UI audit 对每个实际出现的 Stat 检查中文结果和英文精确回退，并覆盖元素分组、时间值与阈值后缀；构建并推送客户端；在 UITestScene 渲染普通属性、宝石与套装属性预览，截图后逐张审图、剥离 PNG 元数据；停止客户端并清理临时目录。数据库自由文本不纳入映射表。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| TOOLTIP-STATS-CN-01 | 遍历当前 System.db 中普通物品、宝石与套装的 Stat 行，调用生产 tooltip localizer。 | 所有当前可见属性标题、分组名、静态后缀和时间单位为中文；数值与区间/百分比格式不变。 | UI audit 按 Stat 记录映射结果与数量。 |
| TOOLTIP-STATS-EN-02 | 对相同 Stat 行调用英语分支。 | 输出与原 `Stats.GetDisplay` 文本逐字一致。 | UI audit 精确字符串比较。 |
| TOOLTIP-STATS-PREVIEW-03 | 使用真实 Weapon/Set ItemInfo 渲染属性行，并用内存 FireAttack AddedStats 构造代表性的镶嵌宝石行。 | 数值为正、中文标签完整可见、无裁切或个人资料；不声称当前 System.db 有 SocketGem ItemInfo。 | 800×600 viewport 中的脱敏裁剪截图。 |
| TOOLTIP-STATS-ISOLATION-04 | 退出客户端并核对临时目录。 | 无 ServerCore、登录、用户数据库或持久化变化；System.db 副本保持只读。 | 脱敏隔离摘要，不发布原始日志或数据库。 |

每项标记 `PASS`、`FAIL`、`BLOCKED` 或 `SKIPPED`。报告交付到 `reports/zircon/classic-ui-chinese/2026-12-04-tooltip-stat-names-r01/`。