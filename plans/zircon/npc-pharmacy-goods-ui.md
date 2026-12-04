# 测试计划 · Zircon / PC 经典界面 / 药房商品面板

- 目标与范围：审计当前 `System.db` 中药房 NPC #214“医神”的 `NPCInfo.EntryPage`/后续 `NPCPage` 是否包含有效 `BuySell` 商品，并检查 `NPCGoodsPanel` 显示的实际物品名与价格。
- 数据边界：仅使用当前 System.db 的真实 NPCPage、NPCGood、ItemInfo 和 CurrencyInfo；中文用现有 `Item.Local()`，英文保留数据库原文。不得构造虚假商品或更改 System.db。
- 源码分支与计划基线：Zircon `fix/npc-dialog-layout-20261202`，计划时源码 SHA `27893cf9327afb67b4938e2007a690d591ff3a2d`。
- 测试环境与操作：Linux、Godot PC 800×600，`UITestScene` 离线预览。中文、英文分别使用全新临时 XDG 根目录和只读 System.db 副本，并设置 `MIR3_EI_ROOT`。不启动 ServerCore、不登录、不连接服务端；不使用 `Users.db`；不点击“购买”或提交物品。
- 呈现限制：若当前定义有有效药房 BuySell 页，直接把该页的真实 Goods 交给经典 `NPCGoodsPanel` 预览。这验证商品面板显示，不等同于服务器脚本实际返回该页；NPC 菜单到商品页的网络跳转仍按独立证据报告。若当前库无有效商品页，相关 UI 用例记 `SKIPPED`，不伪造内容。

| 用例 | 操作步骤 | 预期结果 | 证据 |
|---|---|---|---|
| NPC-PHARMACY-DATA-01 | 加载当前 System.db，检查 NPC #214 医神的入口/后续页、BuySell 类型、Goods 数量、缺失 Item 引用和货币。 | 只汇报真实定义；明确当前菜单是否能静态到达商品页。 | 中英文数据计数和副本 SHA-256。 |
| NPC-PHARMACY-ZH-01 | 若存在有效商品页，用真实 Goods 打开 F1000/NPCGoodsPanel。 | 每行物品名为中文、价格与 NPCGood.CostFor 一致、行无裁切；不选中或购买。无有效页时记 `SKIPPED`。 | 800×600 实屏商品面板截图（如可达）。 |
| NPC-PHARMACY-EN-01 | 英文态用同一商品页和条目复核。 | 物品名逐字回退原文；价格一致；布局相同。无有效页时记 `SKIPPED`。 | 800×600 英文截图与原文断言（如可达）。 |
| NPC-PHARMACY-NOOP-01 | 退出中英文审计并检查临时数据。 | 未触发 NPCBuy 或库存变化；数据库副本哈希不变，Godot/Xvfb 已停止，临时目录删除。 | 进程停止记录、权限和哈希摘要。 |

PASS 要求真实商品页存在时，中英文名称/价格断言和 800×600 面板布局通过；否则如实报告当前定义边界并跳过面板用例。不得以直接预览声称服务器菜单跳转已验证。截图不得含凭据、聊天或个人资料。