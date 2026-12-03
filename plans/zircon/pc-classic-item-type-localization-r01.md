# 测试计划 · Zircon / PC 物品提示 / ItemType 中文化 r01

- 目标与范围：将物品提示中所有当前 `ItemType` 值本地化为中文，消除仅 `Consumable` 被翻译、其余类别显示英文枚举/描述的问题；英文映射保持不变。训练经验、精炼与其它属性行不在本轮范围。
- 对应源码版本或分支：`fix/npc-dialog-layout-20261202`；实现 `GameScene.LocalizeItemTooltipType`，扩展既有 `UIItemTooltipLocaleAudit`，并用 `UITestScene` 展示一个来自真实 `System.db` 的 Weapon 提示预览。报告记录实际客户端提交 SHA。
- 测试环境、客户端数量、角色与数据准备：HX90/Linux；一个 Godot 4.6.3 .NET PC 客户端测试进程，`UITestScene --ui-audit --lang CHINESE`，Xvfb 1280×960（满足审计层 2 倍缩放窗口）；全新临时 XDG 配置。客户端只读加载游戏 `System.db` 中的 ItemInfo，审计构造的 `ClientUserItem` 仅在进程内存中，不启动 ServerCore、不登录账号、不写用户数据库。
- 执行顺序、分工及前置条件：先写入并推送代码；构建 GodotClient；运行既有 UI audit，要求 38 个 ItemType 全部有中文显示、英文回退保持原文，并对真实 System.db Weapon 的 `BuildItemHoverCore` 文本验证“类型: 武器”；查看 test scene 的 DXLabel 提示预览截图。审核截图无个人数据与凭据，剥离元数据并确认像素未变；退出后删除临时 XDG、日志与截图源文件。若 ItemInfo 未加载或隔离路径不符，记录 `BLOCKED`。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| TOOLTIP-TYPE-MAP-01 | 在 `--ui-audit` 中遍历 `ItemType` 枚举并检查中文和英文分支。 | 当前 38 个枚举在中文路径均有中文词条；英文路径逐项保留传入的枚举/描述文本。 | `[UIItemTooltipLocaleAudit] PASS` 运行结果；源码映射表。 |
| TOOLTIP-TYPE-WEAPON-02 | 用当前 `System.db` 的 Weapon `ItemInfo` 构造内存 `ClientUserItem`，调用真实 tooltip builder 并渲染预览。 | 提示包含 `类型: 武器`，中文物品名与其它中文固定字段完整可读。 | `UITestScene` 1280×960 预览截图。 |
| TOOLTIP-TYPE-ISOLATION-03 | 退出测试场景后检查运行状态。 | 没有 ServerCore、登录会话、用户数据或持久化更改；临时用户配置可删除。 | 脱敏隔离核验结论，不发布日志/用户数据库。 |

每项标记 `PASS`、`FAIL`、`BLOCKED` 或 `SKIPPED`。公开报告放在 `reports/zircon/classic-ui-chinese/2026-12-04-item-type-localization-r01/README.md`，仅保留审图通过的截图。