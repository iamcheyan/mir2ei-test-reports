# M16 非 live System.db 副本初步对账

- 记录时间：2026-12-05 18:35 JST。
- 本轮只读输入：非 live 的一次性 `System.db` 副本，版本 `2026.10.18.8`；文件设为只读，导出前后哈希相同。没有打开、复制或修改 ServerCore 正在使用的数据库。
- 白名单来源：官方公开资料页（下列链接）。文档指定的本地 `mir3-website/data/*.json` 路径在此主机不可用；网页呈现的 Zircon Index 标记多为“候选/待复核”，不能替代原始 `game.zircon_index` 字段。
- 结果：**部分快照核对完成；M16 整体未验收**。

## 汇总对照

| 族群 | 官网展示 | 副本导出 | 结论 |
|---|---|---|---|
| 物品 | 371 张卡（366 单件 + 5 套装总览） | ItemInfo 500 条 | 仅按网页候选 Index 做部分 join；302 个唯一候选中 241 个命中 ItemInfo |
| 技能 | 61 项；战 13 / 法 26 / 道 22 | MagicInfo 61 条；Book 物品 61 条 | 数量相同；副本职业分布为 14 / 27 / 20，职业/书本关系有待决差异 |
| 怪物 | 191 种 | MonsterInfo 126 条、MonsterInfoStat 1,391 条 | 网页 152 条带候选 Index，114 个候选索引命中；映射尚未确认 |
| NPC | 230 位活动 NPC | NPCInfo 294 条 | 官网 230 个展示 ID 均能在副本 NPCInfo 找到；未验入口页/服务功能 |
| 地图与刷新 | 627 图、1,757 连接、282 刷怪图、70,664 刷新总量 | MapInfo 627、MovementInfo 1,757、RespawnInfo 2,156 行 / Count 合计 70,664 / 282 图 | 汇总数量一致；不证明 live 文件等价或地图实走可达 |
| 掉落/商店/任务 | — | DropInfo 5,617、NPCGood 932、QuestInfo 38、QuestReward 38 | 只完成候选关系计数；任务攻略与数据库任务不是一对一清单 |

## 获取关系候选

- 302 个网页候选物品索引中，241 个命中 ItemInfo。183 个命中项有正 Chance 的 DropInfo，且关联怪物存在正 Count 的 RespawnInfo；55 个有 NPCGood。48 个既无 DropInfo 也无 NPCGood 候选。任务奖励、采集、箱包和普通玩家实取尚未闭合，因此不判定“死物品”。
- 61 个 Book 与 61 个 MagicInfo 按英文名精确连接 55 个；其中 54 个职业字段一致，52 个学习等级一致。副本中 `Reflect Damage` 同名书籍与 MagicInfo 职业字段不一致。官网把 `移花接玉`、`阴阳法环` 列在道士组，但网页候选映射对应副本中非道士职业字段；原始白名单 JSON 缺失，按 `NEEDS_DB_DECISION` 登记，不改库、不报已确认产品 BUG。
- 61 本书中 49 本有 DropInfo 指向存在 RespawnInfo 的怪物，19 本有 NPCGood 售卖记录；12 本既无 DropInfo 也无 NPCGood。任务、奖励、采集、箱包等其余渠道尚未全部 join，不能据此判定绝版。

## 后续未完成项

本轮没有读取原始本地白名单 JSON，也没有 live DB 版本等价证明；T-01/T-02 的精确全量 join 仍未闭合。T-02 的低/中/高阶普通玩家实取样本、T-03 怪物实际呈现/卡墙检查、T-04 全图传送连通与实机穿门均未执行。没有公布原始 JSON 或数据库记录。

官网来源：[物品](https://mir3.iamcheyan.com/items/index.html)、[技能](https://mir3.iamcheyan.com/skills/index.html)、[怪物](https://mir3.iamcheyan.com/mobs/index.html)、[地图](https://mir3.iamcheyan.com/maps/index.html)、[NPC](https://mir3.iamcheyan.com/npcs/index.html)、[任务](https://mir3.iamcheyan.com/missions/index.html)。此前 M16 数据访问阻塞见 [r02](../2026-12-05-hx90-r02/README.md)。
