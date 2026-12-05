# 玩家仓库分页：实屏验证计划

- 目标与范围：在经典 PC 800×600 客户端中打开 F1001 `StorageDialog`，以 13 个测试物品显出第二页；点击上一页/下一页图标，检查页内物品和固定中文文案。只在 fixture 阶段准备物品并存入仓库；页面验收阶段不再移动物品、不整理、不确认交易或执行购买。
- 对应源码版本或分支：Zircon `fix/npc-dialog-layout-20261202`；运行时代码 `6d79375bcc378baf3bb22a8c75fd56e0750701c5`，当前覆盖台账 `84dfedae8cc700341a08c525cc5049680c4b1f7d`（文档更新）。
- 测试环境与角色：新的临时 Git worktree、ServerCore 输出根、只读 `System.db` 副本和临时 `Users.db`；ServerCore 只绑定 loopback。一个 GUI 注册的普通账号/角色，凭据只存在 0600 临时文件并从 GUI 输入。停服时用仓库 `CharPosSetter` 只修改该角色地图/坐标，放到 NPC #24 相邻格 `(MapInfo.Index=5, 395,116)`。临时 `MasterPassword` 只在 fixture 阶段启用：角色名+主密码 GUI 登录后，用 `@make` 创建 13 个 `System.db` 已确认的不同 ItemName：`Rejuvenation Potion`、`Scroll Of Random Teleport`、`Scroll Of Town Portal`、`Iron Bracer`、`Necklace Of Tranquility`、`Silver Bracelet`、`Gold Necklace`、`Horned Ring`、`Golden Bracelet`、`Magic Bracelet`、`Arisu Bracelet`、`Bracelet Of Exertion`、`Black Crystal Ring`；通过 NPC 正常界面存入仓库。页面验收前停服取基线、清空 MasterPassword 并重启，之后只用普通邮箱账号 GUI 登录。
- 执行顺序与入口：核对 ServerCore cwd、回环监听和实际数据库路径；停服定位到 NPC #24 相邻格。先以普通账号运行临时客户端 `--npc-func-audit-open-only` 诊断步骤，临时 manifest 以 #24 为 storage case 并含同图安全区点 `(408,116)`（System.db SafeZoneInfo 核验）供 fixture 寻址；它用 `ClickNpcAsync`/`ClickNpcLink` 的真实控件路径打开 F1001，已在邻近格时跳过 `@move`，窗口开启后立即返回、不移动物品。确认后关闭该诊断会话；fixture 阶段临时启用 MasterPassword，GUI 注册的同一角色用 `@make` 生成 13 件清单物品并通过 DXItemCell 正常拖放存入仓库；若 NPC 门口格不在安全区，仅在 fixture 阶段用 GM `@move` 找到本图安全格后存取。完成后停服复制基线、清空 MasterPassword 并重启。普通账号只读打开 F1001，截图第一页 12 件；点下一页显示第 13 件；点上一页返回；Escape 关闭。
- 数据纪律：CharPosSetter 只改临时 CharacterInfo 的地图/坐标；`@make` 与必要的安全区 `@move` 仅用于 fixture，所有写入仅在临时 Users.db；fixture 结束后建立物品/金币/邮件基线。页面验收阶段不再存取/整理物品，停服后与基线对比。MasterPassword 临时值权限 0600，不放命令行或报告；不购买、不付款、不操作邮件/附件。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| P01 | fixture 存入 13 件不同物品后，普通玩家打开仓库 | F1001 中文标题可读，第一页显示 12 件 | fixture 操作摘要、第一页截图 |
| P02 | 下一页，再上一页 | 第二页显示第 13 件；返回第一页恢复原 12 件；固定标签无 Hangul | 两个页面截图与脱敏操作摘要 |
| P03 | Escape 关闭并停服 | 页验收阶段未移动物品；金币/邮件与 fixture 后基线相同 | 终态只读 MirDB 审计摘要 |

报告目标目录：`reports/zircon/classic-ui-chinese/2026-12-05-storage-dialog-pagination-localization-r01/`。
