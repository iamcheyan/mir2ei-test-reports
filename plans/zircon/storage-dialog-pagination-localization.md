# 玩家仓库分页：实屏验证计划

- 目标与范围：在经典 PC 800×600 客户端中打开 F1001 `StorageDialog`，以 13 个测试物品显出第二页；点击上一页/下一页图标，检查页内物品和固定中文文案。只在 fixture 阶段准备物品并存入仓库；页面验收阶段不再移动物品、不整理、不确认交易或执行购买。
- 对应源码版本或分支：Zircon `fix/npc-dialog-layout-20261202`；运行时代码 `6d79375bcc378baf3bb22a8c75fd56e0750701c5`，当前覆盖台账 `84dfedae8cc700341a08c525cc5049680c4b1f7d`（文档更新）。
- 测试环境与角色：新的临时 Git worktree、ServerCore 输出根、只读 `System.db` 副本和临时 `Users.db`；ServerCore 只绑定 loopback。一个 GUI 注册的普通账号/角色，凭据只存在 0600 临时文件并从 GUI 输入。fixture 期间停服，使用仓库内 `CharPosSetter` 仅把角色位置设到 System.db 的 NPC #24 避难所杂货商相邻格 (MapInfo.Index 5, 395,116)；临时 `MasterPassword` 仅用于一次 GM `@make` 生成 13 个不同物品并通过 NPC 存入仓库，然后退出该特权会话。数据基线取自 fixture 完成后的停服副本；页面验收时以普通 GUI 登录，不用管理员命令。
- 执行顺序与入口：核对 ServerCore cwd、回环监听和实际数据库路径；完成上面的停服 fixture 并重启；普通账号登录后与 NPC #24 避难所杂货商交谈，打开 Storage 服务的 F1001；截图第一页 12 件；点下一页，确认第二页显示第 13 件；点上一页返回第一页；Escape 关闭窗口。
- 数据纪律：`CharPosSetter` 只改临时 `CharacterInfo` 的地图/坐标；GM `@make` 只用于临时 fixture，且存放在临时用户库。取 fixture 后建立物品/金币/邮件基线；页验收阶段不再存取/整理物品，停服后与该基线对比。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| P01 | fixture 存入 13 件不同物品后，普通玩家打开仓库 | F1001 中文标题可读，第一页显示 12 件 | fixture 操作摘要、第一页截图 |
| P02 | 下一页，再上一页 | 第二页显示第 13 件；返回第一页恢复原 12 件；固定标签无 Hangul | 两个页面截图与脱敏操作摘要 |
| P03 | Escape 关闭并停服 | 页验收阶段未移动物品；金币/邮件与 fixture 后基线相同 | 终态只读 MirDB 审计摘要 |

报告目标目录：`reports/zircon/classic-ui-chinese/2026-12-05-storage-dialog-pagination-localization-r01/`。
