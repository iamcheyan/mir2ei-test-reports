# M16 本地白名单与非 live 副本精确对账 r01

日期：2026-12-06（JST）。结论：`PARTIAL`。

## 环境与核对方法

- 平台：hx90 Linux 6.12.108 x64；快照 `System.db` 版本 `2026.10.18.8`。
- 数据模式：对一次性非 live 副本做只读导出；导出前后文件哈希相同。使用用户提供的官网 `mir3-website/data` JSON，不连接 live 服务，也不读取或修改 live DB。
- 对账步骤：先按官网实体 ID、显式 zircon index 和 alignment 状态归并；再对 ItemInfo、MagicInfo/Book、MonsterInfo、NPCInfo/MapRegion、MapInfo/MovementInfo/RespawnInfo 做精确连接。只发布计数和汇总，行级数据留在受限本机摘要。
- 源代码构建：不适用（数据快照对账；未更改代码）。实机客户端/服务端流程：未执行。

## 结果

| 数据集 | 官网 JSON | 非 live 副本 join 结果 |
|---|---:|---|
| 物品 | 371 卡；366 条有 `game.zircon_index`，311 个唯一索引 | 500 行 ItemInfo 中命中 241 个唯一索引、70 个未命中。47 条 source-confirmed 映射中 10 条未命中；其余 60 个缺失索引仍属 candidate/unconfirmed。 |
| 技能与技能书 | 61 技能；职业 13/26/22 | alignment 有 59 条 source-confirmed、2 条 candidate-only。61 行 MagicInfo 与 61 本 Book；按英文名精确连接 55 项，其中 54 项职业相同、52 项首级学习等级相同。存在职业/身份候选冲突。 |
| 怪物 | 191 种；188 条有索引、148 个唯一索引；43 种页面刷怪数为 0 | 126 行 MonsterInfo 中命中 89 个唯一官网索引。43 条零刷怪记录中，17 条与有刷怪的官网同索引条目共享索引，24 个索引对应活动 RespawnInfo。另有 3 条没有直接 `zircon_index`；其中 1 条只有候选映射、2 条没有 alignment 候选。 |
| NPC | 230 条活动 NPC | 230/230 `npc_index` 命中 NPCInfo；230/230 地图代码与 Region→Map 匹配且没有缺失 Region。227/230 官网坐标等于 PointRegion 中心；另 3 条坐标不同。 |
| 地图与刷新 | 627 图、1,757 连接、282 刷怪图；汇总刷新数 70,664 | 副本 MapInfo/MovementInfo 分别 627/627、1,757/1,757；2,156 条 RespawnInfo 的 Count 合计 70,664。官网逐图 `totalMobCount` 合计 70,685，两个地图行的净差额为 +21。 |
| 技能书来源 | 61 本 Book | 49 本有关联活动怪物的 DropInfo，19 本出现在 NPCGood，12 本暂未见这两类来源。 |
| 任务 | 24 份任务攻略 | 副本有 38 条 QuestInfo；两者并非一对一。 |

## NEEDS_DB_DECISION

`BUG-003`–`BUG-007` 均为本地官网 JSON 与非 live 副本之间的待决差异，不代表 live 缺项或已确认产品故障。具体名称、索引与坐标只留在受限本机摘要，没有上传。

## 未完成

15 件普通玩家实取样本、T-03 怪物渲染/卡墙、T-04 传送连通实机检查未做；副本与 live DB 等价未核实。M16 仍为 `IN_PROGRESS`。
