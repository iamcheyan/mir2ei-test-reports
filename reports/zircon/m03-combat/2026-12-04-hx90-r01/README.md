# M03 战斗用例前置复测

- 记录时间：2026-12-04 23:19 JST。
- 平台：hx90，PC Godot 4.6.3 Mono；客户端与服务端基线 Zircon `7e84b360`。
- 环境：只检查 QaDecB 当前普通客户端；未使用 GM、其他账号、`@move`、数据库或服务重启。
- 计划范围：M03 T-01 新手野外普攻需要真实低级怪物；不将 NPC 误作敌对目标。

## 结果

| 用例 | 结果 | 实际 |
|---|---|---|
| T-01 野外普攻 | BLOCKED | B 当前在比奇县 `[433,370]`；画面只有不明 NPC/服务角色，没有可确认的敌对低级怪物。未发起攻击，避免误击 NPC。见[当前视野](screenshots/B-no-hostile-target.png)。 |
| T-02/T-03 技能学习与施放 | BLOCKED | 未确认角色技能资源或可用技能书；M02 资源报告显示当前可见物品与金币不足。没有施放或改动角色技能。 |
| T-04–T-06 道士闭环、怪物 AI、死亡复活 | BLOCKED | 依赖野外目标、技能/道具与前置战斗用例；本轮未开始。 |

## 范围与隐私

本轮只做目标可达性检查，没有战斗操作，不报告游戏战斗功能失败。截图逐张审核，仅显示普通游戏画面与坐标；无聊天、凭据或 QuestTracker。M02 资源阻塞见[报告 r01](https://github.com/iamcheyan/mir2ei-test-reports/blob/main/reports/zircon/m02-items/2026-12-04-hx90-r01/README.md)，正常地图路线阻塞见[M04 r05](https://github.com/iamcheyan/mir2ei-test-reports/blob/main/reports/zircon/m04-followup/2026-12-04-hx90-r05/README.md)。

## 下一步

到达有白名单低级怪物的野外区域后再执行 M03 T-01；在此之前不做技能、掉落或死亡复活判定。