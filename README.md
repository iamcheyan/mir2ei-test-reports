# MIR2EI 测试档案

这里记录 MIR2EI 相关项目测了什么、在哪个版本测的、结果如何，以及能用来复核的截图。先按项目和模块查找，再按日期查看该次测试和后续复测。

| 项目 / 模块 | 测试计划 | 测试记录 |
|---|---|---|
| Zircon / Issue #247 Pi 批次执行可行性 | [本地 Pi 批次计划](plans/zircon/issue-247-local-pi-batch-runner.md) | [三个自动检查通过；调度器仍待实现](reports/zircon/local-pi-batch-runner/2026-12-21/README.md)；[调度故障恢复本地 PASS、云端 BLOCKED](reports/zircon/issue247-small-requirements/2026-12-21-r14-reliability/README.md) |
| Zircon / M00 与 M04 三端联机、私聊及社交 | [三端聊天与社交计划](plans/zircon/m04-three-client-chat.md) | 等待首轮实测 |
| Zircon / NPC 商店 | — | [普通玩家出售木剑](reports/zircon/npc-shops/2026-12-03-ordinary-weapon-sale/README.md) |
| Zircon / NPC 商店复测 | [普通玩家出售 r02 计划](plans/zircon/npc-shops-ordinary-weapon-sale-r02.md) | [普通玩家出售木剑 r02](reports/zircon/npc-shops/2026-12-03-ordinary-weapon-sale-r02/README.md) |
| Zircon / PC 经典界面中文覆盖 | [经典 UI 中文覆盖计划](plans/zircon/pc-classic-ui-chinese-overlays.md) | [F700/F201/F950 覆盖与复测](reports/zircon/classic-ui-chinese/2026-12-03-f700-f201-f950/README.md) |
| Zircon / PC 经典物品提示中文化 | [提示字段计划](plans/zircon/item-tooltip-localization.md) | [Health/Mana/Consumable/冷却复测](reports/zircon/classic-ui-chinese/2026-12-03-item-tooltip-localization/README.md) |
| Zircon / F201 等级生命魔法运行时标签 | [F201 标签计划](plans/zircon/f201-character-caption-localization.md) | [F201 LEVEL/HP/MP 中文复测](reports/zircon/classic-ui-chinese/2026-12-03-f201-dynamic-labels/README.md) |
| Zircon / PC 经典登录账号密码字段 | [登录标签计划](plans/zircon/pc-classic-login-chinese-labels.md) | [ID/PASSWORD 中文标签](reports/zircon/classic-ui-chinese/2026-12-03-login-labels/README.md) |

[归档与派单规则](AGENTS.md) · [计划模板](templates/plan.md) · [报告模板](templates/report.md)
