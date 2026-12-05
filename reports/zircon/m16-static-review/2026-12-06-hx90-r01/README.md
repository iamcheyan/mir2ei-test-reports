# M16 本地白名单与非 live 副本精确对账 r01

日期：2026-12-06（JST）。结论：`PARTIAL`。

## 环境与核对方法

- 平台：hx90 Linux 6.12.108 x64；快照 `System.db` 版本 `2026.10.18.8`。
- 数据模式：对一次性非 live 副本做只读导出；导出前后文件哈希相同。使用用户提供的官网 `mir3-website/data` JSON，不连接 live 服务，也不读取或修改 live DB。
- 对账步骤：先按官网实体 ID、显式 zircon index 和 alignment 状态归并；再对 ItemInfo、MagicInfo/Book、MonsterInfo、NPCInfo/MapRegion、MapInfo/MovementInfo/RespawnInfo 做精确连接。只发布计数和汇总，行级数据留在受限本机摘要。
- 源代码构建：不适用（数据快照对账；未更改代码）。实机客户端/服务端流程：未执行。

## 结果

| 用例 | 期望 | 实际（非 live 副本） | 状态 |
|---|---|---|---|
| 物品索引 | source-confirmed 官网映射能在 ItemInfo 命中 | 311 个唯一索引命中 241 个；47 条 source-confirmed 中 10 条未命中，另 60 个缺失索引仍为候选 | `NEEDS_DB_DECISION` |
| 技能/技能书 | 职业、身份和学习级别映射一致 | 61 技能；59 条 source-confirmed、2 条 candidate-only；55 个名称连接中 54 个职业相同、52 个首级学习等级相同 | `NEEDS_DB_DECISION` |
| 怪物/刷新 | 官网直接索引与副本定义和刷新关系可核对 | 89/148 个唯一索引命中；3 条无直接索引；43 条零刷怪中 17 条共享有刷怪同索引，24 个索引对应活动 RespawnInfo | `NEEDS_DB_DECISION` |
| NPC 索引/位置 | NPC 索引、地图代码和位置一致 | 230/230 索引与地图代码命中，227/230 坐标等于 PointRegion 中心 | `NEEDS_DB_DECISION` |
| 地图/刷新总量 | 汇总与逐图计数一致 | 汇总都是 70,664；官网逐图总和 70,685，两个地图行净差 +21 | `NEEDS_DB_DECISION` |
| 技能书实取 | 15 件普通玩家样本确认可获取渠道 | 仅静态关系计数：49 本有关联活动怪物的 DropInfo，19 本在 NPCGood，12 本暂未见这两类来源；15 件实取未做 | `SKIPPED` |
| 任务关联 | 任务攻略与 QuestInfo 的关系可逐项核对 | 官网 24 份攻略，副本 38 条 QuestInfo；完整一对一关联未做 | `SKIPPED` |
| T-03/T-04 实机地图 | 实际核对怪物渲染/卡墙和传送可达性 | 本轮未运行游戏内地图流程 | `SKIPPED` |

## NEEDS_DB_DECISION

`BUG-003`–`BUG-007` 均为本地官网 JSON 与非 live 副本之间的待决差异，不代表 live 缺项或已确认产品故障。具体名称、索引与坐标只留在受限本机摘要，没有上传。

## 未完成

15 件普通玩家实取样本、T-03 怪物渲染/卡墙、T-04 传送连通实机检查未做；副本与 live DB 等价未核实。M16 仍为 `IN_PROGRESS`。
